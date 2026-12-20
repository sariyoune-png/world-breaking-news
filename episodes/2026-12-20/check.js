$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');const p="to take to the streets";
  if(!v){r.textContent='Write a sentence first.';return}
  if(new RegExp("\\b(?:take|takes|took|taken|taking)\\s+to\\s+the\\s+streets?\\b",'i').test(v)){r.textContent='Great! Your sentence uses “'+p+'”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “'+p+'” yet. Try again!'};
