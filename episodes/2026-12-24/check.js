$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');const p="to light up";
  if(!v){r.textContent='Write a sentence first.';return}
  if(new RegExp("\\blight(?:s|ed|ing)?\\s+(?:\\w+\\s+)?up\\b|\\blit\\s+(?:\\w+\\s+)?up\\b",'i').test(v)){r.textContent='Great! Your sentence uses “'+p+'”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “'+p+'” yet. Try again!'};
