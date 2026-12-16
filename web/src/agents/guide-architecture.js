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
      {title:'2B. Optional vector search',text:'Find passages with related meanings.',tone:'meaning'},
    ]},
    {title:'3. Combine results · RRF',text:'Combine word and vector results only when enabled.'},
    {title:'4. Optional evidence ranking',text:'Reorder relevant passages only when enabled.',detail:'BM25/off is the checked-in baseline; reviewed local trials have separate scope.'},
    {title:'5. Permitted public checks',frame:'optional',text:'After saved sources, check eligible public pages within current case permission and limits.',detail:'Keep source receipts and repeat affected checks. Separate bulk collection needs its own approval.',note:'Optional · No new allowance · Live supplier messages disabled'},
    {title:'6. Explain and review',text:'Model Service + source and requirement checks',detail:'Private supplier text and derived private names stay local.'},
  ],
  output: ['Supplier shortlist with evidence and open conditions', 'Requirement checks · sources · unanswered questions · draft supplier questions'],
  outputNote: 'Ready / Partial / Blocked describes Research. Check the shortlist here or open Qualification directly.',
};
