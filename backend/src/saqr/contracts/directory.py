"""Typed preparation records. Human column names round-trip as JSON aliases."""
from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Annotated, Any, Literal
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, PlainSerializer, TypeAdapter, field_validator, model_validator

MONEY_NAMES = ('unit_price', 'delivery_charge', 'tax_amount', 'other_charges', 'quoted_total')


def _money_text(value):
    if type(value) is not str:
        raise ValueError('Directory monetary amounts require an exact decimal string; JSON numbers are not accepted')
    if len(value) > 100 or 'e' in value.lower():
        raise ValueError('Use a plain decimal value of at most 100 characters')
    return value


# Keep the existing Decimal storage/limits and valid string syntax. The raw
# input type is checked before Decimal coercion in both API and native saves.
DirectoryAmount = Annotated[Decimal, Field(allow_inf_nan=False),
    BeforeValidator(_money_text, json_schema_input_type=str),
    PlainSerializer(lambda value: format(value, 'f'), return_type=str, when_used='json')]

class DirectoryFields(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="before")
    @classmethod
    def blank_values(cls, value):
        if not isinstance(value, dict): return value
        result = dict(value)
        for key, field in cls.model_fields.items():
            alias = field.alias or key
            selected = alias if alias in result else key
            item = result.get(selected)
            if field.is_required() and isinstance(item,str) and not item.strip():raise ValueError("Required text cannot be blank")
            if item == "" and field.annotation != str: result[selected] = None
            if isinstance(item, bool) and "Decimal" in str(field.annotation): raise ValueError("Numeric data cannot be a boolean")
            if key not in MONEY_NAMES and "Decimal" in str(field.annotation) and item not in (None, ""):
                text = str(item)
                if len(text) > 100 or "e" in text.lower(): raise ValueError("Use a plain decimal value of at most 100 characters")
        return result

    @model_validator(mode="after")
    def explicit_limits(self):
        for name in ("capacity_value", "quantity"):
            value = getattr(self, name, None)
            if value is not None and (not value.is_finite() or value < 0): raise ValueError("Capacity and quantity must be finite and nonnegative")
        start, end = getattr(self, "valid_from", None), getattr(self, "valid_until", None)
        if start and end and start > end: raise ValueError("Validity ends before it starts")
        return self

class SuppliersFields(DirectoryFields):
    @field_validator('website')
    @classmethod
    def company_website(cls,value):
        if value:
            from urllib.parse import urlsplit
            parsed=urlsplit(value)
            if parsed.scheme not in {'http','https'} or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError('Use an explicit http or https company website without credentials')
        return value

    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    supplier_name: str = Field(..., alias='Supplier Name', min_length=1, max_length=10000)
    legal_name: str | None = Field(default=None, alias='Legal Name', max_length=10000)
    website: str | None = Field(default=None, alias='Website', max_length=10000)
    primary_category: str | None = Field(default=None, alias='Primary Category', max_length=10000)
    products_or_services: str = Field(..., alias='Products or Services', min_length=1, max_length=10000)
    country: str | None = Field(default=None, alias='Country', max_length=10000)
    city: str | None = Field(default=None, alias='City', max_length=10000)
    areas_served: str | None = Field(default=None, alias='Areas Served', max_length=10000)
    relationship_status: Literal['Known', 'Previously used', 'Approval recorded', 'Inactive', 'Needs review'] | None = Field(default=None, alias='Relationship Status')
    confirmation_basis: str | None = Field(default=None, alias='Confirmation Basis', max_length=10000)
    confirmed_by: str | None = Field(default=None, alias='Confirmed By', max_length=10000)
    confirmation_date: date | None = Field(default=None, alias='Confirmation Date')
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    record_owner: str | None = Field(default=None, alias='Record Owner', max_length=10000)
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class EvidenceFields(DirectoryFields):
    evidence_id: str = Field(..., alias='Evidence ID', min_length=1, max_length=160)
    supplier_id: str | None = Field(default=None, alias='Supplier ID', max_length=160)
    source_type: Literal['Supplier website', 'Supplier document', 'Buyer record', 'Previous case', 'Directory or hub', 'Web archive', 'Issuer or register', 'Referral', 'Other'] = Field(..., alias='Source Type')
    source_title: str = Field(..., alias='Source Title', min_length=1, max_length=10000)
    source_reference: str = Field(..., alias='Source Reference', min_length=1, max_length=10000)
    source_role: Literal['Supplier', 'Buyer', 'Directory', 'Register', 'Issuer', 'Manufacturer', 'Independent source', 'Unknown'] | None = Field(default=None, alias='Source Role')
    exact_passage_or_observation: str = Field(..., alias='Exact Passage or Observation', min_length=1, max_length=10000)
    statement_type: Literal['Supplier statement', 'Buyer assessment', 'Recorded outcome', 'Issuing-body record', 'Directory lead', 'Other'] | None = Field(default=None, alias='Statement Type')
    published_date: date | None = Field(default=None, alias='Published Date')
    observed_or_captured_date: date | None = Field(default=None, alias='Observed or Captured Date')
    date_checked: date | None = Field(default=None, alias='Date Checked')
    valid_until: date | None = Field(default=None, alias='Valid Until')
    recorded_by: str | None = Field(default=None, alias='Recorded By', max_length=10000)
    review_status: Literal['Unreviewed', 'Reviewed', 'Disputed', 'Withdrawn', 'Superseded'] | None = Field(default=None, alias='Review Status')
    permission_or_reuse_basis: str | None = Field(default=None, alias='Permission or Reuse Basis', max_length=10000)
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    replaces_evidence_id: str | None = Field(default=None, alias='Replaces Evidence ID', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class CapabilitiesFields(DirectoryFields):
    capability_id: str = Field(..., alias='Capability ID', min_length=1, max_length=160)
    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    capability_type: Literal['Service', 'Product', 'Service area', 'Capacity', 'Equipment', 'Deliverables', 'Exclusion', 'Other'] = Field(..., alias='Capability Type')
    statement: str = Field(..., alias='Statement', min_length=1, max_length=10000)
    service_or_product: str | None = Field(default=None, alias='Service or Product', max_length=10000)
    area_or_location: str | None = Field(default=None, alias='Area or Location', max_length=10000)
    capacity_value: Decimal | None = Field(default=None, alias='Capacity Value')
    capacity_unit: str | None = Field(default=None, alias='Capacity Unit', max_length=10000)
    conditions_or_exclusions: str | None = Field(default=None, alias='Conditions or Exclusions', max_length=10000)
    statement_type: Literal['Supplier statement', 'Buyer assessment', 'Recorded outcome', 'Issuing-body record', 'Directory lead', 'Other'] | None = Field(default=None, alias='Statement Type')
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    observed_date: date | None = Field(default=None, alias='Observed Date')
    valid_until: date | None = Field(default=None, alias='Valid Until')
    review_due_date: date | None = Field(default=None, alias='Review Due Date')
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class ContactsFields(DirectoryFields):
    contact_id: str = Field(..., alias='Contact ID', min_length=1, max_length=160)
    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    contact_name: str = Field(..., alias='Contact Name', min_length=1, max_length=10000)
    role: str | None = Field(default=None, alias='Role', max_length=10000)
    email: str | None = Field(default=None, alias='Email', max_length=10000)
    phone: str | None = Field(default=None, alias='Phone', max_length=10000)
    contact_purpose: str | None = Field(default=None, alias='Contact Purpose', max_length=10000)
    preferred_channel: Literal['Email', 'Phone', 'Website form', 'Other', 'Unknown'] | None = Field(default=None, alias='Preferred Channel')
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    last_confirmed_date: date | None = Field(default=None, alias='Last Confirmed Date')
    permitted_use_or_restrictions: str | None = Field(default=None, alias='Permitted Use or Restrictions', max_length=10000)
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class ChecksFields(DirectoryFields):
    check_id: str = Field(..., alias='Check ID', min_length=1, max_length=160)
    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    check_type: Literal['Identity', 'Registration', 'Insurance', 'Certification', 'Authorization', 'Buyer approval', 'Case suitability', 'Other'] = Field(..., alias='Check Type')
    service_or_category: str | None = Field(default=None, alias='Service or Category', max_length=10000)
    area_or_location: str | None = Field(default=None, alias='Area or Location', max_length=10000)
    check_scope: str = Field(..., alias='Check Scope', min_length=1, max_length=10000)
    outcome: Literal['Unknown', 'Passed', 'Conditional', 'Failed', 'Expired', 'Withdrawn'] = Field(..., alias='Outcome')
    conditions_or_missing_checks: str | None = Field(default=None, alias='Conditions or Missing Checks', max_length=10000)
    issuer_or_reviewer: str | None = Field(default=None, alias='Issuer or Reviewer', max_length=10000)
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    checked_date: date | None = Field(default=None, alias='Checked Date')
    valid_from: date | None = Field(default=None, alias='Valid From')
    valid_until: date | None = Field(default=None, alias='Valid Until')
    review_due_date: date | None = Field(default=None, alias='Review Due Date')
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    replaces_check_id: str | None = Field(default=None, alias='Replaces Check ID', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class OffersFields(DirectoryFields):
    offer_record_id: str = Field(..., alias='Offer Record ID', min_length=1, max_length=160)
    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    source_offer_reference: str | None = Field(default=None, alias='Source Offer Reference', max_length=10000)
    revision: str | None = Field(default=None, alias='Revision', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    offer_date: date | None = Field(default=None, alias='Offer Date')
    valid_until: date | None = Field(default=None, alias='Valid Until')
    item_or_service: str = Field(..., alias='Item or Service', min_length=1, max_length=10000)
    scope_and_deliverables: str = Field(..., alias='Scope and Deliverables', min_length=1, max_length=10000)
    quantity: Decimal | None = Field(default=None, alias='Quantity')
    unit: str | None = Field(default=None, alias='Unit', max_length=10000)
    currency: str | None = Field(default=None, alias='Currency', max_length=10000)
    unit_price: DirectoryAmount | None = Field(default=None, alias='Unit Price')
    delivery_charge: DirectoryAmount | None = Field(default=None, alias='Delivery Charge')
    tax_amount: DirectoryAmount | None = Field(default=None, alias='Tax Amount')
    other_charges: DirectoryAmount | None = Field(default=None, alias='Other Charges')
    quoted_total: DirectoryAmount | None = Field(default=None, alias='Quoted Total')
    price_includes_or_excludes: str | None = Field(default=None, alias='Price Includes or Excludes', max_length=10000)
    payment_terms: str | None = Field(default=None, alias='Payment Terms', max_length=10000)
    lead_time_or_schedule: str | None = Field(default=None, alias='Lead Time or Schedule', max_length=10000)
    exclusions: str | None = Field(default=None, alias='Exclusions', max_length=10000)
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class DeliveryFields(DirectoryFields):
    delivery_id: str = Field(..., alias='Delivery ID', min_length=1, max_length=160)
    supplier_id: str = Field(..., alias='Supplier ID', min_length=1, max_length=160)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    order_or_contract_reference: str | None = Field(default=None, alias='Order or Contract Reference', max_length=10000)
    service_or_product: str = Field(..., alias='Service or Product', min_length=1, max_length=10000)
    agreed_deliverables: str | None = Field(default=None, alias='Agreed Deliverables', max_length=10000)
    promised_date: date | None = Field(default=None, alias='Promised Date')
    actual_delivery_date: date | None = Field(default=None, alias='Actual Delivery Date')
    acceptance_outcome: Literal['Accepted', 'Partly accepted', 'Rejected', 'Needs review', 'Not recorded'] | None = Field(default=None, alias='Acceptance Outcome')
    observed_result: str = Field(..., alias='Observed Result', min_length=1, max_length=10000)
    buyer_assessment: str | None = Field(default=None, alias='Buyer Assessment', max_length=10000)
    issues: str | None = Field(default=None, alias='Issues', max_length=10000)
    resolution: str | None = Field(default=None, alias='Resolution', max_length=10000)
    resolution_status: Literal['Open', 'In progress', 'Resolved', 'Disputed', 'Not applicable', 'Unknown'] | None = Field(default=None, alias='Resolution Status')
    recorded_by: str | None = Field(default=None, alias='Recorded By', max_length=10000)
    recorded_date: date | None = Field(default=None, alias='Recorded Date')
    agreement_evidence_id: str | None = Field(default=None, alias='Agreement Evidence ID', max_length=160)
    outcome_evidence_id: str | None = Field(default=None, alias='Outcome Evidence ID', max_length=160)
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

class KnowledgeFields(DirectoryFields):
    knowledge_id: str = Field(..., alias='Knowledge ID', min_length=1, max_length=160)
    knowledge_type: Literal['Checklist', 'Question', 'Terminology', 'Source recommendation', 'Search finding', 'Research gap', 'Lesson', 'Requirement template', 'Other'] = Field(..., alias='Knowledge Type')
    title: str = Field(..., alias='Title', min_length=1, max_length=10000)
    category: str | None = Field(default=None, alias='Category', max_length=10000)
    service_or_product: str | None = Field(default=None, alias='Service or Product', max_length=10000)
    area_or_location: str | None = Field(default=None, alias='Area or Location', max_length=10000)
    supplier_id: str | None = Field(default=None, alias='Supplier ID', max_length=160)
    reusable_content: str = Field(..., alias='Reusable Content', min_length=1, max_length=10000)
    applies_when: str | None = Field(default=None, alias='Applies When', max_length=10000)
    exceptions_or_limits: str | None = Field(default=None, alias='Exceptions or Limits', max_length=10000)
    statement_type: Literal['Supplier statement', 'Buyer assessment', 'Recorded outcome', 'Issuing-body record', 'Directory lead', 'Other'] | None = Field(default=None, alias='Statement Type')
    evidence_id: str | None = Field(default=None, alias='Evidence ID', max_length=160)
    record_owner: str | None = Field(default=None, alias='Record Owner', max_length=10000)
    last_reviewed_date: date | None = Field(default=None, alias='Last Reviewed Date')
    review_due_date: date | None = Field(default=None, alias='Review Due Date')
    access_scope: Literal['Unspecified', 'Workspace', 'Named group', 'Case only', 'Restricted'] | None = Field(default=None, alias='Access Scope')
    allowed_users_or_groups: str | None = Field(default=None, alias='Allowed Users or Groups', max_length=10000)
    case_reference: str | None = Field(default=None, alias='Case Reference', max_length=160)
    replaces_knowledge_id: str | None = Field(default=None, alias='Replaces Knowledge ID', max_length=160)
    notes: str | None = Field(default=None, alias='Notes', max_length=10000)

MONEY_COLUMNS = {name: OffersFields.model_fields[name].alias for name in MONEY_NAMES}
_DIRECTORY_AMOUNT = TypeAdapter(DirectoryAmount)


def legacy_money_fields(fields):
    """Identify retained values that cannot be admitted as new exact Money."""
    legacy = []
    for alias in MONEY_COLUMNS.values():
        value = fields.get(alias)
        if value is None:
            continue
        try:
            _DIRECTORY_AMOUNT.validate_python(value)
        except (ValueError, TypeError):
            legacy.append(alias)
    return legacy


FIELD_MODELS = {'Suppliers': SuppliersFields, 'Evidence': EvidenceFields, 'Capabilities': CapabilitiesFields, 'Contacts': ContactsFields, 'Checks': ChecksFields, 'Offers': OffersFields, 'Delivery': DeliveryFields, 'Knowledge': KnowledgeFields}

class DirectoryInputBase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    data_label: Literal["user_supplied", "development_fixture"] = "user_supplied"
    principal_ids: list[str] = Field(default_factory=list, max_length=100)
    case_id: str | None = None
    source_evidence_id: str | None = None
    source_quotation_id: str | None = None
    references: dict[str, str] = Field(default_factory=dict, max_length=12)
    expected_version: int = Field(default=0, ge=0, strict=True)

    @field_validator('case_id','source_evidence_id','source_quotation_id',mode='before')
    @classmethod
    def empty_optional_reference(cls,value):
        return None if value == '' else value

class SuppliersInput(DirectoryInputBase):
    kind: Literal['Suppliers']
    fields: SuppliersFields

class EvidenceInput(DirectoryInputBase):
    kind: Literal['Evidence']
    fields: EvidenceFields

class CapabilitiesInput(DirectoryInputBase):
    kind: Literal['Capabilities']
    fields: CapabilitiesFields

class ContactsInput(DirectoryInputBase):
    kind: Literal['Contacts']
    fields: ContactsFields

class ChecksInput(DirectoryInputBase):
    kind: Literal['Checks']
    fields: ChecksFields

class OffersInput(DirectoryInputBase):
    kind: Literal['Offers']
    fields: OffersFields

class DeliveryInput(DirectoryInputBase):
    kind: Literal['Delivery']
    fields: DeliveryFields

class KnowledgeInput(DirectoryInputBase):
    kind: Literal['Knowledge']
    fields: KnowledgeFields

DirectoryInput = Annotated[SuppliersInput | EvidenceInput | CapabilitiesInput | ContactsInput | ChecksInput | OffersInput | DeliveryInput | KnowledgeInput, Field(discriminator="kind")]
