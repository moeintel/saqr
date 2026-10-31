import json
from jsonschema import Draft202012Validator
from saqr.model_service.validation import schema_diagnostic


def test_diagnostic_names_missing_contract_fields_without_echoing_private_values():
    schema={'type':'object', 'properties':{'candidates':{'type':'array','items':{
        'type':'object','required':['name','source_id']}}}}
    error=next(Draft202012Validator(schema).iter_errors({'candidates':[{'name':'PRIVATE-SENTINEL'}]}))
    result=schema_diagnostic(error)
    assert result == {'code':'response_schema','keyword':'required',
                      'path':['candidates','item'],'missing_fields':['source_id']}
    assert 'PRIVATE-SENTINEL' not in json.dumps(result)


def test_dynamic_keys_enum_values_and_model_prose_never_enter_diagnostics():
    schema={'properties':{'SECRET-ID':{'enum':['PRIVATE-ALLOWED-VALUE']}}}
    error=next(Draft202012Validator(schema).iter_errors({'SECRET-ID':'REJECTED-MODEL-PROSE'}))
    assert schema_diagnostic(error)=={'code':'response_schema','keyword':'enum','path':['field']}
