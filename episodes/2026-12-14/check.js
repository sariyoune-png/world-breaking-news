$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');
  if(!v){r.textContent='Write a sentence first.';return}
  if(/\bwrap(s|ped|ping)?\s+up\s+(it|them|him|her)\b/i.test(v)){r.innerHTML='<span class="no2">Careful:</span> with a pronoun, say “wrap it up”, not “wrap up it”.';return}
  if(/\bwrap(s|ped|ping)?\b(\s+\w+)?\s+up\b/i.test(v)){r.innerHTML='<span class="ok2">Great!</span> Your sentence uses “wrap up”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “wrap up” yet. Try again!'};
