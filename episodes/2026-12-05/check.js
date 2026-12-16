$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');
  if(!v){r.textContent='Write a sentence first.';return}
  if(/\b(is|are|was|were|'s|'re)\s+(really\s+|getting\s+)?wearing thin\b/i.test(v)||/\bwears? thin\b/i.test(v)){r.innerHTML='<span class="ok2">Great!</span> Your sentence uses “wearing thin”. Now post it in the comments!';return}
  if(/\bwearing thin\b/i.test(v)){r.innerHTML='<span class="no2">Almost!</span> Add “is” or “are”: for example “my patience <b>is</b> wearing thin”.';return}
  r.textContent='Your sentence does not use “wearing thin” yet. Try again!'};
