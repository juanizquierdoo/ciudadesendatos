(function(){
function nf(x){return x==null?"—":String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g,".")}
function df(x,k){return x==null?"—":x.toFixed(k).replace(".",",")}
function norm(s){return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[’']/g,"")}
// tablas ordenables
document.querySelectorAll("table.sortable").forEach(function(t){
  var tb=t.tBodies[0],numbered=t.classList.contains("numbered");
  function sort(col,type,dir){
    var rows=Array.prototype.slice.call(tb.rows);
    function val(r){var c=r.cells[col],v=c.dataset.v;return type==="text"?(v||"").toLowerCase():(v===""||v==null?NaN:parseFloat(v))}
    rows.sort(function(a,b){var x=val(a),y=val(b);
      if(type==="text")return dir*x.localeCompare(y,"es");
      var nx=isNaN(x),ny=isNaN(y);if(nx&&ny)return 0;if(nx)return 1;if(ny)return -1;return dir*(x-y)});
    rows.forEach(function(r,i){tb.appendChild(r);if(numbered)r.cells[0].textContent=i+1});
    t.querySelectorAll("thead th").forEach(function(h){h.removeAttribute("aria-sort")});
    var th=t.querySelectorAll("thead th")[col];th.setAttribute("aria-sort",dir===1?"ascending":"descending");
  }
  t.querySelectorAll("thead button").forEach(function(b){
    b.addEventListener("click",function(){
      var col=+b.dataset.col,type=b.dataset.type,th=b.parentNode,cur=th.getAttribute("aria-sort");
      var dir=cur?(cur==="ascending"?-1:1):(type==="text"?1:-1);sort(col,type,dir)})});
  if(t.dataset.sort){var c=+t.dataset.sort;var b=t.querySelector('thead button[data-col="'+c+'"]');if(b&&!numbered)sort(c,b.dataset.type,-1);else if(b){var th=b.parentNode;th.setAttribute("aria-sort","descending")}}
});
// buscador de la portada
var q=document.getElementById("buscador");
if(q){var li=document.querySelectorAll("#lista li"),cu=document.getElementById("cuenta");
  q.addEventListener("input",function(){var s=norm(q.value.trim()),k=0;
    li.forEach(function(e){var ok=!s||e.dataset.b.indexOf(s)>-1;e.style.display=ok?"":"none";if(ok)k++});
    document.getElementById("lista").classList.toggle("buscando",!!s);
    cu.textContent=k+(k===1?" ciudad":" ciudades");barrios(s)});
  var zd=document.getElementById("zonas-datos"),Z=zd?JSON.parse(zd.textContent):[],rb=document.getElementById("resbarrios");
  Z.forEach(function(z){z.push(norm(z[0]))});
  // ciudades que coinciden, arriba del todo (las que empiezan por lo escrito primero); luego barrios
  var C=[].map.call(li,function(e){var a=e.querySelector("a");return [a.textContent,a.getAttribute("href"),e.querySelector("span").textContent,norm(a.textContent)]});
  function item(txt,href,extra,cls){var e=document.createElement("li"),a=document.createElement("a");a.href=href;a.textContent=txt;
    var sp=document.createElement("span");sp.textContent=extra;e.appendChild(a);e.appendChild(sp);if(cls)e.className=cls;rb.appendChild(e)}
  q.addEventListener("keydown",function(ev){if(ev.key==="Enter"){var a=rb.querySelector("a");if(a){ev.preventDefault();location.href=a.href}}});
  function barrios(s){rb.innerHTML="";if(s.length<2)return;
    C.filter(function(c){return c[3].indexOf(s)>-1}).sort(function(a,b){return (b[3].indexOf(s)===0)-(a[3].indexOf(s)===0)||(a[3].length-b[3].length)}).slice(0,5).forEach(function(c){
      item(c[0],c[1]," · ciudad, "+c[2],"rciu")});
    if(s.length<3)return;
    Z.filter(function(z){return z[4].indexOf(s)>-1}).sort(function(a,b){return (b[4].indexOf(s)===0)-(a[4].indexOf(s)===0)}).slice(0,8).forEach(function(z){
      item(z[0],z[2]+"/#d"+z[3]," · "+z[1]+", distrito "+z[3])})}}
// mapa esquemático
var el=document.getElementById("mapa-datos");
if(el){
  var M=JSON.parse(el.textContent),D=M.distritos,grid=document.getElementById("grid"),panel=document.getElementById("panel"),mctl=document.getElementById("mctl");
  // escala fija, la misma en todas las ciudades (de ESCALA_MAPA en generar_web.py); fuera del rango, el color del extremo
  var MET=[["pct","Peso del alquiler",function(v){return df(v,0)+" %"},"Alquiler sobre renta del hogar (%)"],["alq","Alquiler al mes",function(v){return nf(v)+" €"},"Alquiler mediano al mes (€)"],["renta","Renta del hogar",function(v){return nf(v)+" €"},"Renta neta media del hogar (€ al año)"]],ESC={"pct": [10, 25], "alq": [300, 1100], "renta": [20000, 80000]};
  var mk="pct",tiles=[];
  function u(v,s){return v==="—"?v:v+s}
  function show(r,i){
    var dif=r.pct-M.media.pct,t=i<0?"Pasa el cursor por un distrito.":(r.pct==null?"Muy pocos pisos en alquiler para dar una cifra fiable.":(Math.abs(dif)<0.05?"En la media de la ciudad.":df(Math.abs(dif),1)+" puntos "+(dif>0?"por encima":"por debajo")+" de la media de la ciudad.")+(r.aviso?" Pocos inmuebles en la muestra: interpreta la cifra con cuidado.":""));
    panel.innerHTML="<h3>"+r.nombre+"</h3><p>"+t+"</p><dl><dt>Alquiler mediano</dt><dd>"+u(nf(r.alq)," €/mes")+"</dd><dt>Por m²</dt><dd>"+u(df(r.m2,2)," €")+"</dd><dt>Superficie mediana</dt><dd>"+u(nf(r.sup)," m²")+"</dd><dt>Renta del hogar</dt><dd>"+u(nf(r.renta)," €/año")+"</dd><dt>Alquiler sobre renta</dt><dd>"+u(df(r.pct,1)," %")+"</dd><dt>Inmuebles en la muestra</dt><dd>"+nf(r.inm)+"</dd></dl>";
  }
  D.forEach(function(r,i){
    var b=document.createElement("button");b.type="button";b.className="tile";
    b.style.gridColumn=r.col+1;b.style.gridRow=r.fila+1;b.setAttribute("aria-label",r.aria||("Distrito "+r.n+", "+r.nombre));
    b.innerHTML="<b>"+(r.n<10?"0":"")+r.n+(r.aviso?"*":"")+"</b><span>"+(r.corto||r.nombre)+"</span>";
    b.onmouseenter=b.onfocus=b.onclick=function(){tiles.forEach(function(t,j){t.setAttribute("aria-pressed",String(j===i))});show(r,i)};
    grid.appendChild(b);tiles.push(b)});
  function paint(){
    var met=MET.filter(function(m){return m[0]===mk})[0],mn=ESC[mk][0],mx=ESC[mk][1],f=met[2];
    tiles.forEach(function(b,i){var v=D[i][mk];b.classList.toggle("nd",v==null);if(v==null)return;var t=Math.max(0,Math.min(1,(v-mn)/(mx-mn)));b.style.setProperty("--t",t.toFixed(3));b.style.setProperty("--c",t>.5?"var(--on-acc)":"var(--ink)")});
    document.getElementById("lnom").textContent=met[3];document.getElementById("lmin").textContent="≤ "+f(mn);document.getElementById("lmax").textContent="≥ "+f(mx);
    mctl.querySelectorAll("button").forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.k===mk))});
  }
  MET.forEach(function(m){var b=document.createElement("button");b.type="button";b.textContent=m[1];b.dataset.k=m[0];b.onclick=function(){mk=m[0];paint()};mctl.appendChild(b)});
  paint();show(M.media,-1);
}
})();

// menú lateral (menu_lateral.py): abre y cierra el panel; los enlaces ya están en el HTML
(function(){
var b=document.querySelector(".menu-btn"),m=document.getElementById("menu");
if(!b||!m)return;
var f=document.querySelector(".menu-fondo"),h=document.documentElement;
var aqui=location.pathname.replace(/index\.html$/,"");
m.querySelectorAll("a[href]").forEach(function(a){
  var u=new URL(a.getAttribute("href"),location.href);
  if(!u.hash&&u.pathname.replace(/index\.html$/,"")===aqui){a.setAttribute("aria-current","page");var d=a.closest("details");if(d)d.open=true}
});
function abierto(){return b.getAttribute("aria-expanded")==="true"}
function poner(si,foco){
  b.setAttribute("aria-expanded",String(si));b.setAttribute("aria-label",si?"Cerrar menú":"Abrir menú");
  m.classList.toggle("abierto",si);if(f)f.classList.toggle("abierto",si);h.classList.toggle("menu-abierto",si);
  if(si){var a=m.querySelector('[aria-current="page"]')||m.querySelector("a[href]");setTimeout(function(){a.focus()},30)}
  else if(foco!==false)b.focus();
}
b.addEventListener("click",function(){poner(!abierto())});
document.querySelectorAll("[data-menu-cerrar]").forEach(function(x){x.addEventListener("click",function(){poner(false)})});
// los enlaces a la misma página (#ciudades en la portada) cierran el menú
m.addEventListener("click",function(e){var a=e.target.closest("a[href]");if(a)poner(false,false)});
document.addEventListener("keydown",function(e){
  if(!abierto())return;
  if(e.key==="Escape"){e.preventDefault();poner(false);return}
  if(e.key!=="Tab")return;
  var fs=Array.prototype.filter.call(m.querySelectorAll("a[href],button,summary"),function(x){var d=x.closest("details");return x.tagName==="SUMMARY"||!d||d.open});
  if(!fs.length)return;
  var p=fs[0],u=fs[fs.length-1];
  if(e.shiftKey&&document.activeElement===p){e.preventDefault();u.focus()}
  else if(!e.shiftKey&&document.activeElement===u){e.preventDefault();p.focus()}
});
// volver a una página con el menú abierto (botón Atrás): cerrado
addEventListener("pageshow",function(){if(abierto())poner(false,false)});
})();
