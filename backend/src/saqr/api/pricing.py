"""Case-bound native pricing endpoints; no new service, model or action path."""
from fastapi import Request

from saqr.contracts.pricing import ProductInput, PriceInput, ReuseInput
from saqr.contracts.money import HEADER, require_version
from saqr.storage.pricing import PricingHistory, PricingLimit
from saqr.storage.market_feeds import MarketFeeds
from saqr.contracts.market_feed import AttachFeedRecord


def install_pricing_routes(app):
    @app.exception_handler(PricingLimit)
    async def bound(request, error):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=409, content={'code':'pricing_bound', 'detail':str(error)})

    def store(request):
        principal = request.state.principal
        repository = app.state.repository.scoped(app.state.access.allowed_case_ids(principal, 'case:view'))
        return PricingHistory(repository, principal.id)

    def feeds(request):
        history = store(request)
        return MarketFeeds(history.repo, history.actor, app.state.documents)

    @app.get('/api/cases/{case_id}/pricing/feeds')
    def feed_inventory(case_id: str, request: Request):
        return feeds(request).listing(case_id)

    @app.get('/api/cases/{case_id}/pricing/feeds/{document_id}')
    def feed_preview(case_id: str, document_id: str, request: Request):
        return feeds(request).preview(case_id, document_id)

    @app.post('/api/cases/{case_id}/pricing/feed-records', status_code=201)
    def attach_feed(case_id: str, payload: AttachFeedRecord, request: Request):
        require_version(request.headers.get(HEADER))
        return feeds(request).attach(case_id, payload)

    @app.get('/api/cases/{case_id}/pricing')
    def history(case_id: str, request: Request):
        return store(request).history(case_id)

    @app.get('/api/cases/{case_id}/pricing/catalogue')
    def catalogue(case_id: str, request: Request):
        return store(request).catalogue(case_id)

    @app.get('/api/cases/{case_id}/pricing/sources/{evidence_id}')
    def source(case_id: str, evidence_id: str, request: Request):
        return store(request).source(case_id, evidence_id)

    @app.post('/api/cases/{case_id}/pricing/products', status_code=201)
    def product(case_id: str, payload: ProductInput, request: Request):
        return store(request).save_product(case_id, payload)

    @app.post('/api/cases/{case_id}/pricing/products/{product_id}/revisions', status_code=201)
    def revision(case_id: str, product_id: str, payload: ProductInput, request: Request):
        return store(request).save_product(case_id, payload, product_id)

    @app.post('/api/cases/{case_id}/pricing/observations', status_code=201)
    def observation(case_id: str, payload: PriceInput, request: Request):
        require_version(request.headers.get(HEADER))
        return store(request).save_price(case_id, payload)

    @app.post('/api/cases/{case_id}/pricing/reuse')
    def reuse(case_id: str, payload: ReuseInput, request: Request):
        require_version(request.headers.get(HEADER))
        return store(request).reuse(case_id, payload)

    @app.post('/api/cases/{case_id}/pricing/analysis')
    def analysis(case_id: str, payload: ReuseInput, request: Request):
        require_version(request.headers.get(HEADER))
        return store(request).analysis(case_id, payload)
