$('#trybtn').onclick=()=>{const v=$('#tryin').value.trim();const r=$('#tryres');const p="to pull off";
  if(!v){r.textContent='Write a sentence first.';return}
  if(new RegExp("\\bpull(?:s|ed|ing)?\\b.{0,20}\\boff\\b",'i').test(v)){r.textContent='Great! Your sentence uses “'+p+'”. Now post it in the comments!';return}
  r.textContent='Your sentence does not use “'+p+'” yet. Try again!'};
