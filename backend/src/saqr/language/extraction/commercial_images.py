"""Image interpretations stay separate from exact native financial text."""
from typing import Literal
from pydantic import Field
from .offer_selection import Selection, OfferSelection, PriceSelection
from .commercial import CommercialQuestionsWithheld

IMAGE_VERSION='commercial-source-selection-v4-image-question-sources'
IMAGE_REVIEW_VERSION='commercial-review-verification-v4-image-match'
IMAGE_HOLD='Selected original images require manual review. Pixel-only readings are not verified prices, requirements or satisfied prerequisites.'


class CommercialImagesWithheld(CommercialQuestionsWithheld):
    def __init__(self,reason,**kwargs):
        super().__init__(reason,**kwargs)
        self.args=('AI image review was withheld because the source, model capability or complete-image checks did not pass. '
                   'Review the complete original, then explicitly choose fallback or start a new permitted review. '
                   'Recorded model usage and charges remain; no retry was made.',)


class VisualObservation(Selection):
    kind: Literal['term','prerequisite','drawing','other']
    observation: str = Field(min_length=3,max_length=1500)
    visible_text: str | None = Field(default=None,max_length=2000)


class VisualFinding(Selection):
    image: int = Field(strict=True,ge=0,le=3)
    readability: Literal['readable','partial','unreadable']
    observations: list[VisualObservation] = Field(max_length=8)


class ImageReviewVerdict(Selection):
    """Support and coverage are separate checks; neither establishes truth."""
    text_support: Literal['supported','unsupported','contradicted','unclear']
    materiality: Literal['material','redundant','unclear']
    image_match: Literal['same_image','unclear']
    coverage: Literal['complete','incomplete','unclear']
    missing_details: list[str] = Field(max_length=16)


class ImageOfferSelection(OfferSelection):
    lines: list[PriceSelection] = Field(min_length=0,max_length=600)
    visual_findings: list[VisualFinding] = Field(min_length=1,max_length=4)


def visual_result(findings,images):
    if len(findings)!=len(images) or {item.image for item in findings}!=set(range(len(images))):
        raise ValueError('Every selected original image needs one exact reading; no unknown or repeated image IDs')
    return {'status':'pending_verification','images':[image.metadata() for image in images],
            'readings':[{'source':images[item.image].metadata(),
                         'readability':item.readability,
                         'observations':[note.model_dump(mode='json') for note in item.observations],
                         'item_association':'unverified','original_review_required':True}
                        for item in sorted(findings,key=lambda item:item.image)],
            'notice':'AI image interpretations, not exact text quotations or financial facts. Review the complete original; no responsibility, compliance or satisfied prerequisite is established.'}


def extract_image_offer(model,pages,case_id,*,images,repository,operation_key,requirements=None,
                        buyer_questions=None,buyer_instruction='',retry_of=None,response_observer=None):
    from saqr.contracts.commercial import CommercialQuestionBatch, CommercialQuestionCandidate
    from .offer_selection import extract
    from .commercial import _verify_question_batch, CommercialQuestionsWithheld
    from .commercial import extract_table_offer
    from saqr.model_service.service import ModelUnavailable
    from saqr.domain.validity import clock
    inputs={'source_pages':pages,'buyer_requirements':requirements or [],
            'open_buyer_questions':buyer_questions or [],'buyer_instruction':buyer_instruction,
            'original_images':[image.metadata() for image in images],'as_of_utc':clock().isoformat()}
    native_table=extract_table_offer(pages)
    inputs.update(native_table_lines=[line.model_dump(mode='json') for line in native_table.lines],
                  native_unresolved=list(native_table.unresolved))
    try:
        offer,attribution=extract(model,pages,case_id,repository=repository,operation_key=operation_key,
            images=images,requirements=requirements,buyer_questions=buyer_questions,
            buyer_instruction=buyer_instruction,retry_of=retry_of,response_observer=response_observer,
            as_of_utc=inputs['as_of_utc'])
    except ModelUnavailable as exc:
        raise CommercialImagesWithheld('verification_unavailable',
            attempts=[{'attribution':exc.attribution,'status':'failed'}]) from exc
    sources={}
    questions=[]
    for observation in offer.observations:
        keys=[]
        for source in [observation.source,*observation.supporting_sources]:
            key=next((key for key,value in sources.items() if value==source),None)
            if key is None:
                key=f'source_{len(sources)+1}';sources[key]=source
            keys.append(key)
        questions.append(CommercialQuestionCandidate(dimension=observation.dimension,
            question=observation.question,source_ids=keys))
    inputs.update(extracted_offer_lines=[line.model_dump(mode='json') for line in offer.lines],
                  extracted_offer_unresolved=list(offer.unresolved),
                  source_passages=[{'source_id':key,**source.model_dump()} for key,source in sources.items()])
    result=attribution['visual_review']
    try:
        attribution['question_review']=_verify_question_batch(model,repository,case_id,operation_key,
            CommercialQuestionBatch(observations=questions),sources,inputs,attribution.copy(),response_observer,
            images=images,visual_findings=result['readings'])
    except CommercialQuestionsWithheld as exc:
        raise CommercialImagesWithheld(exc.reason,attempts=exc.attempts,stage_hashes=exc.stage_hashes) from exc
    result['status']='automatically_checked_advisory'
    result['verification']=attribution['question_review']['version']
    if IMAGE_HOLD not in offer.unresolved:offer.unresolved.append(IMAGE_HOLD)
    return offer,attribution
