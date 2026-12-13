/* ExamPilot formatted revision renderer. Untrusted AI output is never inserted directly into the live DOM. */
function formatStudy(root, value) {
  root.classList.add('study-format');
  root.replaceChildren();
  const formulas=[];
  const tokenPrefix='EPMATHPLACEHOLDER'+Math.random().toString(36).slice(2)+'X';
  const source=String(value||'').replace(/\r\n?/g,'\n').replace(/```[\s\S]*?```|`[^`\n]+`|\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([^\n]+?)\\\)|(?<!\\)\$([^$\n]+?)\$/g,(all,a,b,c,d)=>{
    const tex=a??b??c??d;if(tex===undefined||formulas.length>=120||tex.length>1500)return all;
    const idx=formulas.push({tex,display:a!==undefined||b!==undefined})-1;return tokenPrefix+idx+'END';
  });
  const allowed=new Set('H1 H2 H3 H4 H5 H6 P UL OL LI STRONG B EM I CODE PRE BLOCKQUOTE TABLE THEAD TBODY TFOOT TR TH TD HR BR DEL'.split(' '));
  const drop=new Set('SCRIPT STYLE IFRAME OBJECT EMBED SVG MATH IMG VIDEO AUDIO LINK META INPUT FORM BUTTON TEMPLATE'.split(' '));
  try {
    const t=document.createElement('template');
    t.innerHTML=marked.parse(source,{gfm:true,breaks:true,headerIds:false,mangle:false});
    function copy(n,parent){
      if(n.nodeType===3){parent.append(document.createTextNode(n.textContent));return;}
      if(n.nodeType!==1||drop.has(n.tagName))return;
      let target=parent;
      if(allowed.has(n.tagName)){target=document.createElement(n.tagName.toLowerCase());if(n.tagName==='OL'&&/^\d+$/.test(n.getAttribute('start')||''))target.start=Number(n.getAttribute('start'));parent.append(target);}
      for(const c of n.childNodes)copy(c,target);
    }
    for(const n of t.content.childNodes)copy(n,root);
  }catch(e){root.textContent=source;}
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const textNodes=[];while(walker.nextNode())textNodes.push(walker.currentNode);
  const jobs=[];const re=new RegExp(tokenPrefix+'(\\d+)END','g');
  for(const n of textNodes){const text=n.textContent;let match,last=0;const frag=document.createDocumentFragment();re.lastIndex=0;
    while((match=re.exec(text))){frag.append(document.createTextNode(text.slice(last,match.index)));const f=formulas[Number(match[1])];const span=document.createElement('span');span.className=f.display?'ep-math ep-math-block':'ep-math';span.textContent=f.tex;frag.append(span);jobs.push({span,...f});last=re.lastIndex;}
    if(last){frag.append(document.createTextNode(text.slice(last)));n.replaceWith(frag);}
  }
  // MathJax uses only local assets and a restricted TeX package set; no links or HTML macros.
  return (async()=>{if(!jobs.length||!window.MathJax?.startup?.promise)return;try{await window.MathJax.startup.promise;}catch(e){return;}
    for(const {span,tex,display} of jobs){if(!span.isConnected||/\\(?:href|url|class|style|cssId|html\w*|require|includegraphics|unicode|def|gdef|edef|xdef|newcommand|renewcommand|csname|input|write|special)\b/i.test(tex))continue;try{const node=await MathJax.tex2svgPromise(tex,{display});if(!node.querySelector('[data-mml-node="merror"]'))span.replaceChildren(node);}catch(e){/* Keep the readable original formula if typesetting fails. */}}
  })();
}
