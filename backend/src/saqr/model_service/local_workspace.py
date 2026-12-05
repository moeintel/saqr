"""The retained local model connection, inside the shared provider boundary."""
import os
from pathlib import Path

from saqr.controls.local_workspace import ACTOR, TASKS, buyer_case, credential_from_env
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService, ModelUnavailable

class BuyerModel(AccountedModelService):
    """Retain the confirmed connection's narrower actor/task boundary."""
    def _saved_reply_review(self, request, operation_key):
        """Admit one native pending review, never general engagement inference."""
        from saqr.language.extraction.reply import VERSION
        from saqr.storage.database import json_digest
        from saqr.workflows.reply_offer import message, source_binding
        if (request.task != 'clarification' or request.prompt_version != VERSION
                or request.agent != 'supplier_engagement' or request.capability != 'outreach'
                or not isinstance(operation_key, str) or not operation_key.startswith('reply-offer:')
                or not buyer_case(self.repository.database, request.case_id)):
            return False
        row = self.repository.database.fetch_one(
            "SELECT * FROM reply_offer_reviews WHERE case_id=? AND request_key=? AND status='pending'",
            (request.case_id, operation_key.removeprefix('reply-offer:')))
        if not row:
            return False
        source = message(self.repository, request.case_id, row['message_id'])
        return (source['status'] == 'needs_review'
            and self.repository.require_case(request.case_id)['status'] != 'stopped'
            and row['source_sha256'] == source_binding(source)
            and row['context_fingerprint'] == self.repository.context_fingerprint(request.case_id)
            and row['input_fingerprint'] == json_digest({'message_id': source['id'], 'method': 'ai'}))

    def execution_blocker(self, *, case_id=None, task=None):
        if case_id is not None and (task not in TASKS or not buyer_case(self.repository.database, case_id)):
            return 'session_inputs_changed'
        return None

    def complete(self, request, *, operation_key, origin='case_assistance', reservation_id=None):
        from saqr.workflows.specialist_chat import PROMPT_VERSION, LEGACY_PROMPT_VERSION
        if (not request.case_id and request.prompt_version in {PROMPT_VERSION, LEGACY_PROMPT_VERSION}
                and request.requested_by == ACTOR and request.task == 'agent_conversation'):
            return super().complete(request, operation_key=operation_key, origin=origin,
                                    reservation_id=reservation_id)
        saved_reply = (origin == 'case_assistance' and request.case_id
                       and self._saved_reply_review(request, operation_key))
        if not request.case_id or (not saved_reply and self.execution_blocker(case_id=request.case_id, task=request.task)):
            raise ModelUnavailable('This local AI connection is available for buyer-created cases.',
                                   attribution={'not_sent': True})
        if request.prompt_version == PROMPT_VERSION and request.task == 'agent_conversation':
            return super().complete(request, operation_key=operation_key, origin=origin,
                                    reservation_id=reservation_id)
        if request.task == 'agent_conversation' and request.capability not in {'brief', 'qualification', 'comparison'}:
            raise ModelUnavailable('Use the Engage supplier thread to review replies and save drafts.',
                                   attribution={'not_sent': True})
        return super().complete(request, operation_key=operation_key, origin=origin,
                                reservation_id=reservation_id)


def configured_buyer_model(repository, connection):
    from saqr.controls.budget import operating_amount,OperatingAccountingError
    from saqr.model_service.service import UnavailableModelService
    try:
        prices={variable:str(operating_amount(connection[field],common=True))
                for field,variable in [('input_aed_per_million','SAQR_MODEL_INPUT_AED_PER_MILLION'),
                                       ('output_aed_per_million','SAQR_MODEL_OUTPUT_AED_PER_MILLION')]}
    except (OperatingAccountingError,KeyError):
        return AccountedModelService(repository,UnavailableModelService('Accounting setup requires reviewed exact-string model prices. Historical values are retained; no credential was read.'))
    for variable,value in prices.items():os.environ[variable]=value
    key = credential_from_env(Path(connection['key_env_file']), connection['key_name'])
    return BuyerModel(repository, OpenAIProvider(base_url='https://api.openai.com', api_key=key))
