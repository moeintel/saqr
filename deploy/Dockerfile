FROM python:3.14.3-slim@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b AS sqlite-build
RUN apt-get update && apt-get install -y --no-install-recommends build-essential curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build
RUN curl -fsSL https://www.sqlite.org/2026/sqlite-autoconf-3510300.tar.gz -o sqlite.tar.gz \
    && python -c "import hashlib; assert hashlib.sha256(open('sqlite.tar.gz','rb').read()).hexdigest() == '81f5be397049b0cae1b167f2225af7646fc0f82e4a9b3c48c9ea3a533e21d77a'" \
    && tar -xzf sqlite.tar.gz \
    && cd sqlite-autoconf-3510300 \
    && ./configure --prefix=/opt/saqr-sqlite --enable-fts5 \
    && make -j2 && make install

# Compile a pinned IANA release for the system zoneinfo reader used by Python.
FROM sqlite-build AS timezone-build
WORKDIR /build/timezone
RUN curl -fsSL https://data.iana.org/time-zones/releases/tzdata2026f.tar.gz -o tzdata.tar.gz \
    && echo '01b4a91cec5167ed48c11e8ab78f2048cead78ce94b0cafcad0ae8c5a3044d3d  tzdata.tar.gz' | sha256sum -c - \
    && tar -xzf tzdata.tar.gz \
    && test "$(cat version)" = 2026f \
    && zic -d /opt/saqr-zoneinfo africa antarctica asia australasia europe northamerica southamerica etcetera factory backward \
    && cp version zone.tab zone1970.tab zonenow.tab iso3166.tab /opt/saqr-zoneinfo/

# Match the engine build that passed the isolated OCR regressions.
FROM sqlite-build AS ocr-build
RUN apt-get update && apt-get install -y --no-install-recommends autoconf automake libtool pkg-config libleptonica-dev libarchive-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build/tesseract
RUN curl -fsSL https://github.com/tesseract-ocr/tesseract/archive/refs/tags/5.5.3.tar.gz -o tesseract.tar.gz \
    && echo '9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884  tesseract.tar.gz' | sha256sum -c - \
    && tar -xzf tesseract.tar.gz \
    && cd tesseract-5.5.3 \
    && ./autogen.sh \
    && ./configure --prefix=/opt/saqr-tesseract --disable-shared \
    && make -j2 && make install

FROM python:3.14.3-slim@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b AS runtime
COPY --from=timezone-build /opt/saqr-zoneinfo /opt/saqr-zoneinfo
ENV TZDIR=/opt/saqr-zoneinfo PYTHONTZPATH=/opt/saqr-zoneinfo
RUN python -c 'from datetime import UTC, datetime; from zoneinfo import ZoneInfo; assert datetime(2026, 11, 2, tzinfo=ZoneInfo("America/Havana")).astimezone(UTC) == datetime(2026, 11, 2, 4, tzinfo=UTC)'
COPY --from=sqlite-build /opt/saqr-sqlite /opt/saqr-sqlite
ENV LD_LIBRARY_PATH=/opt/saqr-sqlite/lib
RUN python -c "import sqlite3; assert sqlite3.sqlite_version_info == (3,51,3), sqlite3.sqlite_version; sqlite3.connect(':memory:').execute('CREATE VIRTUAL TABLE search_probe USING fts5(content)')"

RUN apt-get update && apt-get install -y --no-install-recommends libleptonica6 libarchive13t64 libstdc++6 libgomp1 tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ocr-build /opt/saqr-tesseract/bin/tesseract /opt/saqr-tesseract/bin/tesseract
COPY --from=ocr-build /opt/saqr-tesseract/share/tessdata/configs/tsv /usr/share/tesseract-ocr/5/tessdata/configs/tsv
ENV PATH=/opt/saqr-tesseract/bin:$PATH TESSDATA_PREFIX=/usr/share/tesseract-ocr/5/tessdata

WORKDIR /app
COPY backend /app/backend
COPY web /app/web
COPY course-map.html README.md AGENTS.md /app/
COPY config /app/config
COPY docs /app/docs
COPY brand/saqr-paper-relief.png brand/saqr-signature-al-hurr.png /app/brand/
COPY evaluations /app/evaluations
COPY tests /app/tests
COPY deploy/README.md deploy/docker-compose.yml /app/deploy/
COPY deploy/requirements.lock /app/requirements.lock
RUN pip install --no-cache-dir --require-hashes -r /app/requirements.lock \
    && pip install --no-cache-dir --no-deps /app/backend \
    && python -c "import pypdfium2; from saqr.integrations.documents.ocr import engine_identity; identity=engine_identity()[1]; assert identity['engine'] == 'tesseract 5.5.3', identity; assert identity['data_sha256'] == '7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2', identity; print(identity)"
RUN mkdir -p /app/var/documents /app/var/mailbox

ENV PYTHONPATH=/app/backend/src \
    SAQR_DATABASE_PATH=/app/var/saqr.db \
    SAQR_DOCUMENT_PATH=/app/var/documents \
    SAQR_MAILBOX_PATH=/app/var/mailbox \
    SAQR_WEB_PATH=/app/web/src

EXPOSE 4310
CMD ["saqr-api", "--container"]

# Test-only dependencies stay out of the default production target.
FROM runtime AS verification
COPY deploy/requirements-test.lock /app/requirements-test.lock
RUN pip install --no-cache-dir --require-hashes -r /app/requirements-test.lock

FROM runtime AS production
