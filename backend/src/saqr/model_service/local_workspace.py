"""The retained local model connection, inside the shared provider boundary."""
import os
from pathlib import Path

from saqr.controls.local_workspace import ACTOR, TASKS, buyer_case, credential_from_env
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService, ModelUnavailable

class BuyerModel(AccountedModelService):
    """Retain the confirmed connection's narrower actor/task boundary."""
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
        if not request.case_id or self.execution_blocker(case_id=request.case_id, task=request.task):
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
    from saqr.controls.budget import amount
    for field, variable in [('input_aed_per_million', 'SAQR_MODEL_INPUT_AED_PER_MILLION'),
                            ('output_aed_per_million', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION')]:
        value = str(connection[field])
        if amount(value) < 0:
            raise ValueError('The retained model price cannot be negative.')
        os.environ[variable] = value
    key = credential_from_env(Path(connection['key_env_file']), connection['key_name'])
    return BuyerModel(repository, OpenAIProvider(base_url='https://api.openai.com', api_key=key))
