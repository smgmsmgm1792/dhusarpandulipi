(function(){
var grid=document.getElementById("grid");if(!grid)return;
var tiles=[].slice.call(grid.children),st={status:"",lang:"",genre:"",sort:"recent",q:""};
var p=new URLSearchParams(location.search);["status","lang","genre","sort"].forEach(function(k){if(p.get(k))st[k]=p.get(k)});
function sync(){document.querySelectorAll(".chips").forEach(function(c){var k=c.dataset.k;c.querySelectorAll("button").forEach(function(b){b.classList.toggle("on",b.dataset.v===st[k])})})}
function apply(){
  var n=0,q=st.q.trim().toLowerCase();
  var cmp={recent:function(a,b){return a.dataset.a<b.dataset.a?1:-1},author:function(a,b){return a.dataset.au.localeCompare(b.dataset.au)},title:function(a,b){return a.dataset.t.localeCompare(b.dataset.t)},score:function(a,b){return (+b.dataset.r||0)-(+a.dataset.r||0)||a.dataset.t.localeCompare(b.dataset.t)}}[st.sort];
  tiles.slice().sort(cmp).forEach(function(t){
    var ok=(!st.status||t.dataset.s===st.status)&&(!st.lang||t.dataset.l===st.lang)&&(!st.genre||t.dataset.g===st.genre)&&(!q||t.dataset.q.indexOf(q)>-1);
    t.style.display=ok?"":"none";if(ok)n++;grid.appendChild(t)});
  document.getElementById("cnt").textContent=n;
  var em=document.getElementById("empty");if(!em){em=document.createElement("p");em.id="empty";em.className="mut";grid.parentNode.insertBefore(em,grid.nextSibling)}
  em.textContent=n?"":"No books match these filters. Try “All”, or another language or kind.";em.style.display=n?"none":"";
  var u=new URLSearchParams();["status","lang","genre"].forEach(function(k){if(st[k])u.set(k,st[k])});if(st.sort!=="recent")u.set("sort",st.sort);
  history.replaceState(null,"",location.pathname+(u.toString()?"?"+u:""));
}
document.querySelectorAll(".chips").forEach(function(c){c.addEventListener("click",function(ev){var b=ev.target.closest("button");if(!b)return;st[c.dataset.k]=b.dataset.v;sync();apply()})});
document.getElementById("q").addEventListener("input",function(ev){st.q=ev.target.value;apply()});
sync();apply();
})();
