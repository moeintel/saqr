CREATE TABLE catalogue_assets (
 id TEXT PRIMARY KEY, content_hash TEXT NOT NULL, media_type TEXT NOT NULL,
 local_path TEXT NOT NULL, source_label TEXT NOT NULL, created_at TEXT NOT NULL
);
ALTER TABLE catalogue_assets ADD COLUMN uploaded_by TEXT;
ALTER TABLE catalogue_assets ADD COLUMN case_id TEXT REFERENCES cases(id);
CREATE TABLE categories (
 id TEXT PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
 description TEXT NOT NULL DEFAULT '', artwork_asset_id TEXT REFERENCES catalogue_assets(id),
 accent TEXT NOT NULL, sort_order INTEGER NOT NULL DEFAULT 0, archived_at TEXT,
 aliases_json TEXT NOT NULL DEFAULT '[]', version INTEGER NOT NULL DEFAULT 1
);
ALTER TABLE cases ADD COLUMN category_id TEXT REFERENCES categories(id);
ALTER TABLE cases ADD COLUMN category_version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE suppliers ADD COLUMN logo_asset_id TEXT REFERENCES catalogue_assets(id);
ALTER TABLE suppliers ADD COLUMN logo_version INTEGER NOT NULL DEFAULT 1;
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-01','a60b9a2323172b6f3ca53efac475f825be1e942ddb74c8a3a788eb52526dea08','image/png','/src/assets/categories/category-01.png','CRISP vendor catalogue category 01','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-01','End-User IT','category-art-01','#276a76',1);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-02','a679acb60a76da3b849abd3759df02b2609e16c3bcad015a8981ed7d3e15a206','image/png','/src/assets/categories/category-02.png','CRISP vendor catalogue category 02','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-02','Research & Labs','category-art-02','#726486',2);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-03','71068b1259cf9710fccca31d355900ffd617f2b0c7412a3745da6763eb742f0e','image/png','/src/assets/categories/category-03.png','CRISP vendor catalogue category 03','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-03','IT Infrastructure & Cloud','category-art-03','#3d6681',3);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-04','f4ab7872b9e082ca313d9971e743d64c18b9ff99ca2e7c66d0a0bad064c69a9e','image/png','/src/assets/categories/category-04.png','CRISP vendor catalogue category 04','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-04','Library & Academic Content','category-art-04','#877451',4);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-05','e0d3c3f4cad9571679dc0e8bff91a319493b04f64ea0d9486ef2ca3fbc523be6','image/png','/src/assets/categories/category-05.png','CRISP vendor catalogue category 05','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-05','Events & Hospitality','category-art-05','#a17c59',5);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-06','1a4674e8ce92fccd8012cee19e9049db2bf0b9ae1f90c8564e674f0d46a9b2fc','image/png','/src/assets/categories/category-06.png','CRISP vendor catalogue category 06','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-06','Marketing & Media','category-art-06','#8c5c6e',6);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-07','f620a297e5350cee82839d5a46f47e4cc1cd321e9f07bd1b06734e8f609a3f0e','image/png','/src/assets/categories/category-07.png','CRISP vendor catalogue category 07','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-07','Travel & Logistics','category-art-07','#547b77',7);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-08','4a5a90804c125b22501f33ef8637a77bf60f7af88f1321c2b2870c02af754949','image/png','/src/assets/categories/category-08.png','CRISP vendor catalogue category 08','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-08','Furniture & Physical Assets','category-art-08','#8a755d',8);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-09','97fa9583347aed6d9db9381aade2b86c7c517cb0ca60317edd7713da008926dd','image/png','/src/assets/categories/category-09.png','CRISP vendor catalogue category 09','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-09','Recruitment & Development','category-art-09','#7b6688',9);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-10','8928476eca2495cc7c724ebba3ac63068ddde089ecc230c2c1fbac4b05ae050d','image/png','/src/assets/categories/category-10.png','CRISP vendor catalogue category 10','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-10','Legal & Compliance','category-art-10','#69798e',10);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-11','adadd1579740aead130e12ee2485af6b8f55ea75d6d38f70a1d56ac5f45259b7','image/png','/src/assets/categories/category-11.png','CRISP vendor catalogue category 11','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-11','Consulting Services','category-art-11','#607d76',11);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-12','a0e39034a3c539283e567a95df09c5b733c0778a55384fabdbce6fd86007ede2','image/png','/src/assets/categories/category-12.png','CRISP vendor catalogue category 12','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-12','Facilities & Maintenance','category-art-12','#7b8268',12);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-13','7275f5b0eb2249b232f4a2062cd321472bfc60958e502a4d2100b94b241cfe7f','image/png','/src/assets/categories/category-13.png','CRISP vendor catalogue category 13','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-13','Health, Safety & Security','category-art-13','#8a7963',13);
INSERT INTO catalogue_assets(id,content_hash,media_type,local_path,source_label,created_at) VALUES ('category-art-14','98a18124ebb760b787008379fcacca6e7e73a6270e7292dfddf560f134b99529','image/png','/src/assets/categories/category-14.png','CRISP vendor catalogue category 14','2026-10-18');
INSERT INTO categories(id,name,artwork_asset_id,accent,sort_order) VALUES ('cat-14','Capital Projects','category-art-14','#786d61',14);
UPDATE cases SET category_id=(SELECT id FROM categories WHERE lower(trim(name))=lower(trim(cases.category)));
CREATE TABLE record_sequences (kind TEXT PRIMARY KEY, last_number INTEGER NOT NULL);
ALTER TABLE cases ADD COLUMN serial_number INTEGER;
WITH ranked AS (SELECT id,ROW_NUMBER() OVER (ORDER BY created_at,id) AS n FROM cases)
UPDATE cases SET serial_number=(SELECT n FROM ranked WHERE ranked.id=cases.id);
CREATE UNIQUE INDEX cases_serial_number ON cases(serial_number);
INSERT INTO record_sequences VALUES ('cases',(SELECT COALESCE(MAX(serial_number),0) FROM cases));
CREATE TRIGGER cases_assign_serial AFTER INSERT ON cases
WHEN NEW.serial_number IS NULL BEGIN
 UPDATE record_sequences SET last_number=last_number+1 WHERE kind='cases';
 UPDATE cases SET serial_number=(SELECT last_number FROM record_sequences WHERE kind='cases') WHERE id=NEW.id;
END;
ALTER TABLE suppliers ADD COLUMN serial_number INTEGER;
WITH ranked AS (SELECT id,ROW_NUMBER() OVER (ORDER BY created_at,id) AS n FROM suppliers)
UPDATE suppliers SET serial_number=(SELECT n FROM ranked WHERE ranked.id=suppliers.id);
CREATE UNIQUE INDEX suppliers_serial_number ON suppliers(serial_number);
INSERT INTO record_sequences VALUES ('suppliers',(SELECT COALESCE(MAX(serial_number),0) FROM suppliers));
CREATE TRIGGER suppliers_assign_serial AFTER INSERT ON suppliers
WHEN NEW.serial_number IS NULL BEGIN
 UPDATE record_sequences SET last_number=last_number+1 WHERE kind='suppliers';
 UPDATE suppliers SET serial_number=(SELECT last_number FROM record_sequences WHERE kind='suppliers') WHERE id=NEW.id;
END;
ALTER TABLE quotations ADD COLUMN serial_number INTEGER;
WITH ranked AS (SELECT id,ROW_NUMBER() OVER (ORDER BY created_at,id) AS n FROM quotations)
UPDATE quotations SET serial_number=(SELECT n FROM ranked WHERE ranked.id=quotations.id);
CREATE UNIQUE INDEX quotations_serial_number ON quotations(serial_number);
INSERT INTO record_sequences VALUES ('quotations',(SELECT COALESCE(MAX(serial_number),0) FROM quotations));
CREATE TRIGGER quotations_assign_serial AFTER INSERT ON quotations
WHEN NEW.serial_number IS NULL BEGIN
 UPDATE record_sequences SET last_number=last_number+1 WHERE kind='quotations';
 UPDATE quotations SET serial_number=(SELECT last_number FROM record_sequences WHERE kind='quotations') WHERE id=NEW.id;
END;
ALTER TABLE evidence ADD COLUMN serial_number INTEGER;
WITH ranked AS (SELECT id,ROW_NUMBER() OVER (ORDER BY created_at,id) AS n FROM evidence)
UPDATE evidence SET serial_number=(SELECT n FROM ranked WHERE ranked.id=evidence.id);
CREATE UNIQUE INDEX evidence_serial_number ON evidence(serial_number);
INSERT INTO record_sequences VALUES ('evidence',(SELECT COALESCE(MAX(serial_number),0) FROM evidence));
CREATE TRIGGER evidence_assign_serial AFTER INSERT ON evidence
WHEN NEW.serial_number IS NULL BEGIN
 UPDATE record_sequences SET last_number=last_number+1 WHERE kind='evidence';
 UPDATE evidence SET serial_number=(SELECT last_number FROM record_sequences WHERE kind='evidence') WHERE id=NEW.id;
END;
ALTER TABLE messages ADD COLUMN serial_number INTEGER;
WITH ranked AS (SELECT id,ROW_NUMBER() OVER (ORDER BY created_at,id) AS n FROM messages)
UPDATE messages SET serial_number=(SELECT n FROM ranked WHERE ranked.id=messages.id);
CREATE UNIQUE INDEX messages_serial_number ON messages(serial_number);
INSERT INTO record_sequences VALUES ('messages',(SELECT COALESCE(MAX(serial_number),0) FROM messages));
CREATE TRIGGER messages_assign_serial AFTER INSERT ON messages
WHEN NEW.serial_number IS NULL BEGIN
 UPDATE record_sequences SET last_number=last_number+1 WHERE kind='messages';
 UPDATE messages SET serial_number=(SELECT last_number FROM record_sequences WHERE kind='messages') WHERE id=NEW.id;
END;
