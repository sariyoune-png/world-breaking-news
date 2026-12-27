$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');const p="to turn to";
  if(!v){r.textContent='Write a sentence first.';return}
  if(new RegExp("\\bturn(?:s|ed|ing)?\\s+to\\b",'i').test(v)){r.textContent='Great! Your sentence uses “'+p+'”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “'+p+'” yet. Try again!'};
