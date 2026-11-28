import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const asOf=Date.UTC(2026,10,28,12);let tick=0;
class Clock extends Date{constructor(...args){super(...(args.length?args:[asOf]));}static now(){return asOf+tick++;}}
const fixture=()=>[{id:'t1',title:'Alpha Story',author:'Alice Writer',genre:'Fiction',isbn:'111-ALPHA',year:2020},{id:'t2',title:'Beta Science',author:'Bob Researcher',genre:'Science',isbn:'222-BETA',year:2021},{id:'t3',title:'Gamma History',author:'Cara Historian',genre:'History',isbn:'333-GAMMA',year:2022}];
async function adapter(model,variant="arabic"){
 const html=fs.readFileSync(variant==="original"?`originals/${model}.html`:`dist/${model}/index.html`,'utf8');
 const code=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(m=>m[1]).join('\n');
 const elements=new Map(),storage=new Map();
 const get=id=>{if(!elements.has(id))elements.set(id,{id,value:'',hidden:false,textContent:'',innerHTML:'',dataset:{},style:{},listeners:{},classList:{add(){},remove(){},toggle(){},contains(){return false;}},addEventListener(type,fn){this.listeners[type]=fn;},focus(){},reset(){},querySelector:()=>get('dummy'),querySelectorAll:()=>[]});return elements.get(id);};
 const document={getElementById:get,querySelector:s=>get(s.startsWith('#')?s.slice(1):s),querySelectorAll:()=>[],body:{style:{}},addEventListener(){}};
 const context=vm.createContext({Date:Clock,Math,console,TextEncoder,Uint8Array,crypto:crypto.webcrypto,structuredClone,setTimeout:()=>0,clearTimeout(){},document,window:{scrollTo(){}},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)}});
 const run=s=>vm.runInContext(s,context),read=s=>JSON.parse(JSON.stringify(run(s)));
 get('genre-filter').value=model==='grok'?'all':'ALL';get('status-filter').value='all';
 await run(code);
 if(model==='grok')run(`refresh=()=>{};renderAuthArea=()=>{};toast=()=>{};showConfirm=(title,message,callback)=>callback();`);
 else run(`renderAll=()=>{};showToast=()=>{};`);
 const common={model,name:model==='gemini'?'جيميني':'غروك',get,run,read,storage,
  search(query='',genre='All',availability='All'){
   get('search-input').value=query;get('genre-filter').value=genre==='All'?(model==='grok'?'all':'ALL'):genre;
   if(model==='grok')get('status-filter').value=availability==='All'?'all':availability==='Available'?'available':'borrowed';
   else{context.__filter=availability==='All'?'ALL':availability==='Available'?'AVAILABLE':'UNAVAILABLE';run('availFilter=__filter;');}
   run('renderCatalog()');return get(model==='grok'?'book-grid':'catalog-list').innerHTML;
  },
  setBookForm(id,data){for(const [key,value]of Object.entries({'book-title':data.title,'book-author':data.author,'book-genre':data.genre,'book-isbn':data.isbn||'','book-year':2020,'book-notes':'','book-copies':data.copies||1,[model==='grok'?'book-id':'edit-book-id']:id||''}))get(key).value=String(value);},
  add(data){this.setBookForm(null,data);if(model==='grok')run('saveBook({preventDefault(){}})');else get('book-form').listeners.submit({preventDefault(){}});},
  edit(id,data){this.setBookForm(id,data);if(model==='grok')run('saveBook({preventDefault(){}})');else get('book-form').listeners.submit({preventDefault(){}});},
  setRole(role){if(model==='grok'){context.__role=role;run(`currentUser=__role?{id:'reader',name:'Test Reader',username:'reader',role:__role}:null;`);}},
  remove(id){context.__id=id;if(model==='grok')run('deleteBook(__id)');else get('admin-books-tbody').listeners.click({target:{closest:selector=>selector==='[data-delete-id]'?{dataset:{deleteId:id}}:null}});}
 };
 if(model==='grok')return {...common,
  reset(){context.__books=fixture().map(b=>({...b,status:'available',borrower:null,borrowerId:null,borrowedAt:null,dueDate:null}));run(`books=structuredClone(__books);users=[{id:'reader',username:'reader',name:'Test Reader',role:'admin'}];currentUser=users[0];currentBorrowId=null;`);},
  books:()=>read('books'),available:id=>{context.__id=id;return run(`books.find(b=>b.id===__id)?.status==='available'?1:0`);},
  loans:()=>read(`books.filter(b=>b.status==='borrowed').map(b=>({id:b.id,bookId:b.id,dueDate:b.dueDate,borrower:b.borrower}))`),
  borrow(id){context.__id=id;run('openBorrowModal(__id)');get('loan-days').value='14';run('confirmBorrow({preventDefault(){}})');},
  return(id){context.__id=id;run('returnBook(__id)');},
  roundtrip(){run('saveBooks();books=[];loadBooks()');},
  overdue(id,due){context.__id=id;context.__due=due;return run('books.find(b=>b.id===__id).dueDate=__due;Boolean(isOverdue(books.find(b=>b.id===__id)))');},
  multipleCopies:()=>false,
  localRoleGuard(){this.setRole(null);this.add({title:'Forbidden',author:'X',genre:'Fiction'});return this.books().length===3;},
  async loginCheck(){const hash=await run("hashPassword('testpass')");context.__hash=hash;run(`users=[{id:'reader',username:'reader',name:'Test Reader',role:'member',passwordHash:__hash}];currentUser=null;`);get('login-username').value='reader';get('login-password').value='wrong';await run('handleLogin({preventDefault(){}})');assert.equal(run('currentUser'),null);get('login-password').value='testpass';await run('handleLogin({preventDefault(){}})');assert.equal(read('currentUser').id,'reader');return true;}
 };
 return {...common,
  reset(){context.__books=fixture().map(b=>({...b,totalCopies:1,notes:''}));run(`state={books:structuredClone(__books),loans:[]};availFilter='ALL';`);},
  books:()=>read('state.books'),available:id=>{context.__id=id;return run('availableCopies(state.books.find(b=>b.id===__id))');},loans:()=>read('state.loans'),
  borrow(id){context.__id=id;run('openBorrowModal(__id)');get('borrower-name').value='Test Reader';get('borrow-book-id').value=id;get('borrow-form').listeners.submit({preventDefault(){}});},
  return(id){get('loans-tbody').listeners.click({target:{closest:()=>({dataset:{returnId:id}})}});},
  roundtrip(){run('saveState();state={books:[],loans:[]};state=loadState()');},
  overdue(id,due){context.__id=id;context.__due=due;return run('state.loans.find(l=>l.id===__id).dueDate=__due;Boolean(isOverdue(__due))');},
  multipleCopies(){run('state.books[0].totalCopies=2');this.borrow('t1');this.borrow('t1');return this.loans().length===2&&this.available('t1')===0;},
  localRoleGuard(){this.add({title:'Open admin',author:'X',genre:'Fiction'});return this.books().length===3;},loginCheck:()=>null
 };
}
const checks=[
 ['Search by title',a=>{assert(a.search(' ALPHA ').includes('Alpha Story'));assert(!a.search(' ALPHA ').includes('Beta Science'));}],
 ['Search by author',a=>{assert(a.search('bob researcher').includes('Beta Science'));assert(!a.search('bob researcher').includes('Alpha Story'));}],
 ['Search by ISBN',a=>assert(a.search('111-alpha').includes('Alpha Story'))],
 ['Genre filter',a=>{assert(a.search('','Science').includes('Beta Science'));assert(!a.search('','Science').includes('Alpha Story'));}],
 ['No matching result',a=>{const output=a.search('absent');assert(!output.includes('Alpha Story'));assert(!output.includes('Beta Science'));}],
 ['Borrow changes availability',a=>{a.borrow('t1');assert.equal(a.available('t1'),0);assert.equal(a.loans().length,1);}],
 ['Unavailable titles cannot be borrowed twice',a=>{a.borrow('t1');a.borrow('t1');assert.equal(a.loans().length,1);}],
 ['Availability filter',a=>{a.borrow('t1');const output=a.search('','All','Unavailable');assert(output.includes('Alpha Story'));assert(!output.includes('Beta Science'));}],
 ['Default fourteen-day due date',a=>{a.borrow('t1');assert.equal(a.loans()[0].dueDate,'2026-12-12');}],
 ['Return restores stock',a=>{a.borrow('t1');a.return(a.loans()[0].id);assert.equal(a.available('t1'),1);assert.equal(a.loans().length,0);}],
 ['Saved state reload',a=>{a.borrow('t1');a.roundtrip();assert.equal(a.books().length,3);assert.equal(a.available('t1'),0);}],
 ['Admin adds a book',a=>{a.add({title:'New title',author:'New author',genre:'Fiction'});assert.equal(a.books().length,4);assert(a.books().some(b=>b.title==='New title'));}],
 ['Admin edits a book',a=>{a.edit('t1',{title:'Revised title',author:'Alice Writer',genre:'Fiction'});assert.equal(a.books().find(b=>b.id==='t1').title,'Revised title');}],
 ['Admin deletes an available book',a=>{a.remove('t3');assert.equal(a.books().length,2);}],
 ['Empty title rejected',a=>{a.add({title:'   ',author:'Author',genre:'Fiction'});assert.equal(a.books().length,3);}],
 ['Due today / overdue distinction',a=>{a.borrow('t1');const id=a.loans()[0].id;assert.equal(a.overdue(id,'2026-11-28'),false);assert.equal(a.overdue(id,'2026-11-27'),true);}]
];
const extra=[
 ['Multiple copies of a title',a=>a.multipleCopies()],
 ['Blocks removal while title is on loan',a=>{a.borrow('t1');a.remove('t1');return a.books().some(b=>b.id==='t1');}],
 ['Local role check blocks unauthenticated admin writes',a=>a.localRoleGuard()]
];
const runs=[];
for(const model of ['gemini','grok']){
 const a=await adapter(model),required=[],diagnostics=[];
 for(const [name,check]of checks){a.reset();try{await check(a);required.push({name,passed:true});}catch(e){required.push({name,passed:false,error:e.message});}}
 for(const [name,check]of extra){a.reset();try{diagnostics.push({name,provided:await check(a)});}catch(e){diagnostics.push({name,provided:false,error:e.message});}}
 a.reset();const authentication=await a.loginCheck();
 const bytes=fs.statSync(`dist/${model}/index.html`).size;
 const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
 const reference=await adapter(model,"original"),referenceRequired=[];
 for(const [name,check]of checks){reference.reset();try{await check(reference);referenceRequired.push({name,passed:true});}catch(e){referenceRequired.push({name,passed:false,error:e.message});}}
 assert.deepEqual(required.map(t=>t.passed),referenceRequired.map(t=>t.passed),'Arabic localization must preserve original test outcomes');
 assert(fs.readFileSync(`dist/${model}/index.html`,'utf8').includes('lang="ar" dir="rtl"'));
 runs.push({name:a.name,model,required,diagnostics,authentication,bytes,originalBytes:fs.statSync(`originals/${model}.html`).size,referenceRequired,localizedSha256:hash(`dist/${model}/index.html`),sha256:hash(`originals/${model}.html`)});
}
const result={date:'2026-11-28',requiredTests:checks.length,method:'Node VM execution of original functions and event handlers with DOM/localStorage substitutes. Identical three-title, three-copy fixture; fixed date 28 November 2026 at noon UTC. Grok shared tests run as an authorized local administrator; login tested separately. Arabic presentation localized; original English files preserved. Both original and localized scripts run the same tests, with matching outcomes.',runs};
fs.writeFileSync('dist/results.json',JSON.stringify(result,null,2));
console.log(JSON.stringify(runs.map(r=>({name:r.name,passed:r.required.filter(t=>t.passed).length,total:checks.length,diagnostics:r.diagnostics,authentication:r.authentication,bytes:r.bytes})),null,2));
if(runs.some(r=>r.required.some(t=>!t.passed)))process.exitCode=1;
