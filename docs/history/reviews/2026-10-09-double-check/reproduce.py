"""Read-only probes. No database, model or external service is used."""
import json
from saqr.agents.commercial_comparison import compare
from saqr.language.matching.gates import evaluate_gate

requirements = [
    {'key':'quantity','label':'Quantity','value':1,'mandatory':True,'operator':'gte'},
    {'key':'lead_time_days','label':'Delivery','value':5,'mandatory':True,'operator':'lte'},
]
suppliers = [{'id':'free','name':'Zero-total offer'},{'id':'paid','name':'Paid offer'}]
quotations = [
    {'supplier_id':supplier['id'],'revision':1,'currency':'AED','unit_price':str(amount),
     'quantity':1,'delivery_charge':'0','lead_time_days':1,'minimum_order_quantity':1,'terms':{}}
    for supplier, amount in zip(suppliers, [0, 100])
]
ranking = compare(requirements=requirements, suppliers=suppliers, quotations=quotations,
                  evidence=[], minimum_comparable_quotes=1)
licence = {'key':'licensed','label':'Valid licence','value':True,'mandatory':True,'operator':'true'}
expected = [(True,'pass'),(False,'fail'),('yes','pass'),('no','fail'),('false','fail'),('unconfirmed','unknown')]
gates = [{'source_value':value,'expected':status,
          'actual':evaluate_gate(licence,value,'synthetic-evidence').status.value}
         for value,status in expected]
negative = compare(requirements=[licence], suppliers=[suppliers[1]], quotations=[quotations[1]],
                   evidence=[{'id':'synthetic-evidence','supplier_id':'paid','claim_key':'licensed',
                              'value':'false','evidence_status':'supported'}], minimum_comparable_quotes=1)
print(json.dumps({
    'zero_total_ranking':{'expected_supplier':'free','actual_supplier':ranking['recommendation']['supplier_id'],
                         'mandatory_conditions_pass':all(g['status']=='pass' for r in ranking['comparison'] for g in r['gates'])},
    'required_condition':gates,
    'negative_text_recommendation':{'expected_eligible':False,'actual_eligible':negative['comparison'][0]['eligible'],
                                    'actual_status':negative['status']},
},indent=2))
