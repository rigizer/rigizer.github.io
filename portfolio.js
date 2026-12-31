const root = document.documentElement;
const find = selector => document.querySelector(selector);
const theme = find('#theme');
function applyTheme(light) {
  root.classList.toggle('light', light);
  theme.textContent = light ? '☾' : '☀';
}
applyTheme(localStorage.theme === 'light');
theme.onclick = () => {
  applyTheme(!root.classList.contains('light'));
  localStorage.theme = root.classList.contains('light') ? 'light' : 'dark';
};
const language = find('#lang');
language.onclick = () => {
  language.textContent = root.lang.toUpperCase();
  root.lang = root.lang === 'ko' ? 'en' : 'ko';
};
function menu(open){
  find('#links').classList.toggle('open',open);
  find('#menu').setAttribute('aria-expanded',String(open));
}
find('#menu').onclick = () => menu(!find('#links').classList.contains('open'));
find('#links').onclick = () => menu(false);
document.addEventListener('keydown', e => { if(e.key==='Escape') menu(false); });
const more = find('.more');
let expanded;
window.onbeforeprint = () => { expanded = [...document.querySelectorAll("details:not([open])")]; expanded.forEach(d => d.open = true); };
window.onafterprint = () => { expanded?.forEach(d => d.open = false); };
find('#resume').onclick = () => window.print();
const dialog = find('dialog');
dialog.onclick = () => dialog.close();
document.querySelectorAll('.photos a').forEach(link => {
  link.onclick = e => {
    e.preventDefault();
    const photo = find('dialog img');
    photo.src = link.href;
    photo.alt = link.firstChild.alt;
    dialog.showModal();
  };
});
document.querySelectorAll('.copy').forEach(button => {
  const value = button.textContent;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(value);
      button.textContent = '✓ '+value;
      setTimeout(() => button.textContent = value,1500);
    } catch {
      window.prompt('Copy',value);
    }
  };
});
function addLink(parent,url,title){
  const a = document.createElement('a');
  a.href = url;
  a.textContent = title+' ↗';
  find(parent).append(a);
}
fetch('activity.json').then(response => response.json()).then(data => {
  for(const [day,level] of Object.entries(data.calendar || {})){
    const cell = document.createElement("i");
    cell.title = day+" · "+level+"/4";
    if(+level) cell.style.background = ["","#34599a","#427ae7","#639fff","#9bcbff"][+level];
    find("#calendar").append(cell);
  }
  for(const [name,[stars,forks]] of Object.entries(data.repos)){
    const node = find('[data-repo="'+CSS.escape(name)+'"]');
    if(node) node.textContent = '★ '+stars+' · '+forks+' forks';
  }
  find('#release').textContent = data.release+' ↗';
  for (const [name, count] of data.languages) {
    const item = document.createElement('li');
    item.append(name);
    for (const lang of ['ko', 'en']) {
      const unit = document.createElement('span');
      unit.lang = lang;
      unit.textContent = lang === 'ko' ? count+'개' : count+(count === 1 ? ' repo' : ' repos');
      item.append(unit);
    }
    find('#languages ul').append(item);
  }
  for(const [hash,title] of data.commits)
    addLink('#commits','https://github.com/rigizer/galaxybook3go-ubuntu/commit/'+hash,hash+'  '+title);
  for(const [title,url] of data.posts)
    if(url.startsWith('https://codespeed.tistory.com/')) addLink('#posts',url,title);
}).catch(()=>{find('#commits').textContent='GitHub ↗';});
