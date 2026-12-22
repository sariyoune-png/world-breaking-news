$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');const p="to set the tone";
  if(!v){r.textContent='Write a sentence first.';return}
  if(new RegExp("\\bset(?:s|ting)?\\s+the\\s+tone\\b",'i').test(v)){r.textContent='Great! Your sentence uses “'+p+'”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “'+p+'” yet. Try again!'};
