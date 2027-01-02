for(const [p,sol] of Object.entries(__KEYS__)){
 const sec=document.getElementById('p'+p),inputs=[];
 sec.querySelectorAll('td').forEach(cell=>{
 if(!cell.textContent.includes('＿＿'))return;
 const a=document.createElement('input');
 a.setAttribute('aria-label',sec.querySelector('h2').textContent+' '+cell.parentNode.rowIndex+'行目 '+cell.parentNode.cells[0].textContent+' '+cell.closest('table').rows[0].cells[cell.cellIndex].textContent);
 a.inputMode=sol[inputs.length]<0?'text':'numeric';a.autocomplete='off';cell.replaceChildren(a);inputs.push(a);
 });
 const b=document.createElement('button'),o=document.createElement('p');
 b.textContent='このページの表を採点（'+inputs.length+'欄）';o.setAttribute('role','status');

function readInt(raw){
 const s=raw.trim().replace(/[０-９，－]/g,c=>String.fromCharCode(c.charCodeAt(0)-65248)).replace(/−/g,'-');
 if(!/^-?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)$/.test(s))return null;
 const x=Number(s.replace(/,/g,''));return Number.isSafeInteger(x)?x:null;
}
let graded=false;
function changed(){
 if(!graded)return;
 graded=false;
 inputs.forEach(a=>{a.style.removeProperty('background');a.removeAttribute('aria-invalid')});
 o.textContent='変更済み、再採点してください';
}
inputs.forEach(a=>a.addEventListener('input',changed));
b.onclick=()=>{
 let n=0;
 inputs.forEach((a,i)=>{
  const ok=readInt(a.value)===sol[i];
  a.style.background=ok?'#d4f3ee':'#ffe2bc';a.setAttribute('aria-invalid',!ok);n+=ok;
 });
 graded=true;
 o.textContent=n+' / '+sol.length+' 正解。'+(n===sol.length?'数字がそろいました。判断の理由も紙に書こう。':'オレンジの欄を見直そう。入力の形式や単位も確認しよう。');
};

 sec.querySelector('table:last-of-type').after(b,o);
}
const zoom = document.getElementById('zoom');
if (zoom) zoom.onclick = () => {
  const big = document.querySelector('.enlarge').classList.toggle('open');
  zoom.textContent = big ? '全体を表示' : '図を拡大して横に動かす';
  zoom.setAttribute('aria-pressed', big);
};
