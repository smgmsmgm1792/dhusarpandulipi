(function(){
var lib=document.getElementById("lib"),pool=document.getElementById("pool");if(!lib)return;
var tiles=[].slice.call(pool.children);
var st={status:"",lang:"",genre:"",sort:"author",q:""};
var p=new URLSearchParams(location.search);["status","lang","genre","sort"].forEach(function(k){if(p.get(k))st[k]=p.get(k)});
var LANGS=[["en","English books","ইংরেজি"],["bn","বাংলা বই","Bengali"]];
var MON=["January","February","March","April","May","June","July","August","September","October","November","December"];
function col(l){return new Intl.Collator(l==="bn"?"bn":"en",{sensitivity:"base",numeric:true})}
function el(t,c,h){var x=document.createElement(t);if(c)x.className=c;if(h!=null)x.innerHTML=h;return x}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function firstLetter(t,l){t=t.replace(/^(the|a|an)\s+/i,"").trim();var ch=t.charAt(0);return l==="en"?ch.toUpperCase():ch}
function sync(){document.querySelectorAll(".chips").forEach(function(c){var k=c.dataset.k;c.querySelectorAll("button").forEach(function(b){b.classList.toggle("on",b.dataset.v===st[k])})})}
function groups(list,l){
  var C=col(l),by=function(a,b){return C.compare(a.dataset.t,b.dataset.t)},G=[],m={};
  function put(key,label,sk,t){if(!m[key]){m[key]={label:label,sk:sk,items:[]};G.push(m[key])}m[key].items.push(t)}
  list.forEach(function(t){var d=t.dataset;
    if(st.sort==="author"){if(d.af)put("a:"+d.af,d.af,d.ak,t);else put("~",l==="bn"?"সংকলন ও সম্পাদিত":"Anthologies & edited volumes","\uffff",t)}
    else if(st.sort==="title"){var f=firstLetter(d.t,l);put("t:"+f,f,f,t)}
    else if(st.sort==="recent"){var y=d.a.slice(0,7);put("r:"+y,MON[+y.slice(5)-1]+" "+y.slice(0,4),y,t)}
    else{var r=+d.r;var b=r>=90?"90 and above":r>=80?"80 – 89":r>=70?"70 – 79":r>0?"Below 70":"Not yet scored";put("s:"+b,b,r>=90?0:r>=80?1:r>=70?2:r>0?3:4,t)}
  });
  if(st.sort==="recent")G.sort(function(a,b){return a.sk<b.sk?1:-1});
  else if(st.sort==="score")G.sort(function(a,b){return a.sk-b.sk});
  else G.sort(function(a,b){return C.compare(a.sk,b.sk)});
  G.forEach(function(g){g.items.sort(st.sort==="recent"?function(a,b){return a.dataset.a<b.dataset.a?1:-1}:st.sort==="score"?function(a,b){return (+b.dataset.r)-(+a.dataset.r)||by(a,b)}:by)});
  return G;
}
function apply(){
  var q=st.q.trim().toLowerCase(),n=0;lib.innerHTML="";
  var jump=document.getElementById("lj");jump.innerHTML="";
  LANGS.forEach(function(L){
    if(st.lang&&st.lang!==L[0])return;
    var list=tiles.filter(function(t){var d=t.dataset;return d.l===L[0]&&(!st.status||d.s===st.status)&&(!st.genre||d.g===st.genre)&&(!q||d.q.indexOf(q)>-1)});
    if(!list.length)return;n+=list.length;
    var G=groups(list,L[0]),na=st.sort==="author"?G.filter(function(g){return g.sk!=="\uffff"}).length:0;
    var sec=el("section","lsec "+L[0]);sec.id="sec-"+L[0];
    sec.appendChild(el("h2","lsh",esc(L[1])+" <small>"+list.length+" books"+(na?" · "+na+" authors":"")+"</small>"));
    var idx=el("div","lidx");var seen={};var wrap=el("div","gwrap");sec.appendChild(wrap);
    G.forEach(function(g,i){
      var gid=L[0]+"-"+i,k=g.items.length,grp=el("div","lgrp"+(k>=3?" wide":""));grp.id=gid;grp.style.setProperty("--n",Math.min(k,3));
      grp.appendChild(el("h3","lgh",'<span>'+esc(g.label)+'</span>'+(k>1?'<i>'+k+'</i>':'')));
      var gr=el("div","gt");g.items.forEach(function(t){gr.appendChild(t)});grp.appendChild(gr);wrap.appendChild(grp);
      if(st.sort==="author"){var f=g.sk==="\uffff"?"…":firstLetter(g.sk,L[0]);if(!seen[f]){seen[f]=1;idx.appendChild(el("a","",esc(f))).href="#"+gid}}
    });
    if(st.sort==="author"&&idx.children.length>3){var row=el("div","ljrow");row.appendChild(el("span","",L[0]==="bn"?"বাংলা":"English"));row.appendChild(idx);jump.appendChild(row)}
    lib.appendChild(sec);
  });
  if(!n)lib.appendChild(el("p","mut","No books match these filters. Try “All”, or another language or kind."));
  document.getElementById("cnt").textContent=n;
  var u=new URLSearchParams();["status","lang","genre"].forEach(function(k){if(st[k])u.set(k,st[k])});if(st.sort!=="author")u.set("sort",st.sort);
  history.replaceState(null,"",location.pathname+(u.toString()?"?"+u:""));
}
document.querySelectorAll(".chips").forEach(function(c){c.addEventListener("click",function(ev){var b=ev.target.closest("button");if(!b)return;st[c.dataset.k]=b.dataset.v;sync();apply()})});
var qi=document.getElementById("q"),tm;qi.addEventListener("input",function(ev){clearTimeout(tm);tm=setTimeout(function(){st.q=ev.target.value;apply()},150)});
// tap a cover: show the blurb in a card
var sh=document.getElementById("sheet"),sin=sh.querySelector(".sin");
function closeSheet(){sh.hidden=true;document.body.classList.remove("noscroll")}
sh.querySelector(".sbk").onclick=closeSheet;sh.querySelector(".shx").onclick=closeSheet;
document.addEventListener("keydown",function(ev){if(ev.key==="Escape"&&!sh.hidden)closeSheet()});
lib.addEventListener("click",function(ev){
  var t=ev.target.closest("a.tile");if(!t||!t.dataset.x||ev.metaKey||ev.ctrlKey)return;
  ev.preventDefault();var d=t.dataset,img=t.querySelector("img");
  var lab={review:"From my review",notes:"Notes",blurb:"About the book"}[d.xk]||"";
  var sc=+d.r?'<span class="ssc">'+d.r+'<small>/100</small></span>':"";
  sin.innerHTML=(img?'<img src="'+img.getAttribute("src")+'" alt="">':"")+'<div><h2 id="sht">'+esc(d.t)+'</h2><p class="au">'+esc(d.au)+sc+'</p><p class="slab">'+lab+'</p><p class="stx">'+esc(d.x)+'</p><a class="btn" href="'+t.getAttribute("href")+'">Open the book page</a></div>';
  sh.classList.toggle("bn",d.l==="bn");sh.hidden=false;document.body.classList.add("noscroll");sh.querySelector(".shx").focus();
});
sync();apply();
})();
