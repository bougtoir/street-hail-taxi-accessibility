(function(){var f=document.getElementById('f');if(!f)return;var box=document.getElementById('catbox');
function upd(){var j=f.querySelector('input[name=judgment]:checked');box.style.display=(j&&j.value==='INVALID')?'block':'none';}
f.addEventListener('change',upd);upd();
document.querySelectorAll('.panels img').forEach(function(i){i.addEventListener('click',function(){i.classList.toggle('big');});});})();
