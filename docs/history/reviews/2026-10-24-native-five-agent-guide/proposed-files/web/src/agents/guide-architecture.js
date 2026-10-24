// Match the approved composition without treating its old proposed content as authority.
export const researchArchitecture = {
  title: 'From request to supplier candidates',
  subtitle: 'One main flow. Evidence and unanswered questions stay visible.',
  input: ['Your sourcing request', 'The confirmed need, location, timing and research limits.'],
  inputNote: 'Saved cases / Private directory / Saved public sources',
  stages: [
    {title:'1. Confirm and screen',frame:'check',text:'Requirements · permissions · supported facts',detail:'Exclude proven mismatches. Missing or conflicting facts stay Unknown.'},
    {branches:[
      {title:'2A. Word search · BM25',text:'Match words, names and identifiers.',tone:'words'},
      {title:'2B. Vector search',text:'Find passages with related meanings.',tone:'meaning'},
    ]},
    {title:'3. Combine results · RRF',text:'Combine the two ordered search lists.'},
    {title:'4. TinyBERT evidence ranking',text:'Put the most relevant passages first.',detail:'Local processing under the approved trial settings.'},
    {title:'5. Further public collection',frame:'optional',text:'Skip this stage unless a separate approved job is needed.',detail:'Add permitted pages to the saved index, then explicitly repeat the search.',note:'Optional · Live collection disabled · Skip this stage when unavailable or unnecessary'},
    {title:'6. Explain and review',text:'Model Service + source and requirement checks',detail:'Private supplier text and derived private names stay local.'},
  ],
  output: ['Supplier candidates with evidence and gaps', 'Requirement checks · sources · unanswered questions · draft supplier questions'],
  outputNote: 'Ready / Partial / Blocked · You select any transfer to Qualification',
};
