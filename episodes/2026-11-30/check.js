$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');
  if(!v){r.textContent='Write a sentence first.';return}
  if(/\bput off (it|them|him|her)\b/i.test(v)){r.innerHTML='<span class="no2">Careful:</span> with a pronoun, say “put it off”, not “put off it”.';return}
  if(/\b(put|puts|putting)\b(\s+\w+)?\s+off\b/i.test(v)){r.innerHTML='<span class="ok2">Great!</span> Your sentence uses “put off”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “put off” yet. Try again!'};
