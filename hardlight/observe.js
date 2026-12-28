(limit => {
    const cap = 100, walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_ELEMENT);
    const elements = [document.documentElement];
    while (elements.length < limit && walker.nextNode()) elements.push(walker.currentNode);
    const truncated = !!walker.nextNode();
    // A 2,000-node walk bounds this pass too. Preserve all observed overlay
    // rectangles instead of invalidating the page after 100 small SVG paths.
    const overlays=[];
    for(const e of elements) {
        const s=getComputedStyle(e);
        if(s.display==='none' || s.visibility!=='visible' || Number(s.opacity)===0) continue;
        if(['absolute','fixed','sticky'].includes(s.position) || s.zIndex!=='auto' || s.pointerEvents==='none') {
            const rect=e.getBoundingClientRect();
            if(rect.width>0&&rect.height>0)overlays.push({element:e,rect});
        }
    }
    const result = {viewport:{width:innerWidth,height:innerHeight},
        reduced_motion:matchMedia('(prefers-reduced-motion: reduce)').matches,
        missing_accessible_names:[], duplicate_ids:[], broken_images:[], contrast:[],
        horizontal_overflow:{detected:false,scroll_width:Math.max(document.documentElement.scrollWidth,document.body?.scrollWidth||0),elements:[]},
        coverage:{sampled_elements:elements.length,truncated,scope:'main document light DOM only; initial state',
                  names:'heuristic name/label presence, not the full accessible-name algorithm',
                  contrast:'simple opaque sRGB text only; unknown is not a pass',finding_counts:{},findings_truncated:{}}};
    result.horizontal_overflow.detected = result.horizontal_overflow.scroll_width > innerWidth + 1;
    const add = (key, value) => {
        result.coverage.finding_counts[key] = (result.coverage.finding_counts[key] || 0) + 1;
        const list = key === 'overflow_elements' ? result.horizontal_overflow.elements : result[key];
        if (list.length < cap) list.push(value); else result.coverage.findings_truncated[key] = true;
    };
    const describe = e => ({tag:e.tagName.toLowerCase(),id:(e.id||'').slice(0,200)});
    const text = e => {
        if (!e) return '';
        const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT); let output='',count=0;
        while (w.nextNode() && count++ < 20 && output.length < 500) output += w.currentNode.data.slice(0,200);
        return output.trim().slice(0,500);
    };
    const name = e => {
        const references=(e.getAttribute('aria-labelledby')||'').slice(0,2000).trim().split(/\s+/).slice(0,10);
        if (references.some(id => text(document.getElementById(id)))) return true;
        if ((e.getAttribute('aria-label')||'').trim()) return true;
        if (e.labels && Array.from(e.labels).slice(0,20).some(label => text(label))) return true;
        if (e.tagName==='INPUT') {
            if (['submit','reset'].includes(e.type)) return true;
            if (['button'].includes(e.type) && e.value.trim()) return true;
            if (e.type==='image' && (e.getAttribute('alt')||'').trim()) return true;
        }
        if (['BUTTON','A'].includes(e.tagName) || ['button','link'].includes(e.getAttribute('role'))) {
            if (text(e)) return true;
            const images=e.getElementsByTagName('img');
            for(let i=0;i<Math.min(images.length,10);i++) if((images[i].getAttribute('alt')||'').trim()) return true;
        }
        return !!(e.getAttribute('title')||'').trim();
    };
    // Values below are observations, never a contrast verdict. Only the
    // native engine classifies paint and applies reading-size thresholds.
    const contrast = (e, style, rect) => {
        const item={...describe(e),html:e.namespaceURI==='http://www.w3.org/1999/xhtml',
            foreground:style.color,background:style.backgroundColor,fill:style.webkitTextFillColor,
            stroked:parseFloat(style.webkitTextStrokeWidth)!==0,size:parseFloat(style.fontSize),
            weight:parseFloat(style.fontWeight),inset:false,clip:false,effects:false};
        let ancestor=e,depth=0;
        item.backdrops=[];item.capped=truncated;
        while(ancestor && depth++<32) {
            const s=getComputedStyle(ancestor);
            if(ancestor!==e&&item.backdrops.length<16){
                const ar=ancestor.getBoundingClientRect();
                item.backdrops.push({color:s.backgroundColor, covers:ar.left<=rect.left&&ar.top<=rect.top&&ar.right>=rect.right&&ar.bottom>=rect.bottom});
            }
            item.inset ||= /\binset\b/.test(s.boxShadow);
            item.clip ||= s.backgroundClip!=='border-box'||s.webkitBackgroundClip!=='border-box';
            item.effects ||= Number(s.opacity)!==1||s.backgroundImage!=='none'||s.filter!=='none'||
                s.backdropFilter!=='none'||s.mixBlendMode!=='normal'||s.textShadow!=='none'||s.maskImage!=='none';
            for(const pseudo of ['::before','::after']) {
                item.effects ||= !['none','normal'].includes(getComputedStyle(ancestor,pseudo).content);
            }
            ancestor=ancestor.parentElement;
        }
        item.deep=!!ancestor;
        item.overlay=overlays.some(o=>o.element!==e&&!o.element.contains(e)&&
            o.rect.left<rect.right&&o.rect.right>rect.left&&o.rect.top<rect.bottom&&o.rect.bottom>rect.top);
        item.outside=rect.right<=0||rect.bottom<=0||rect.left>=innerWidth||rect.top>=innerHeight;
        const x=Math.max(0,Math.min(innerWidth-1,(rect.left+rect.right)/2));
        const y=Math.max(0,Math.min(innerHeight-1,(rect.top+rect.bottom)/2));
        const top=document.elementFromPoint(x,y);
        item.occluded=top!==e&&!e.contains(top);
        return item;
    };
    const ids=new Map();
    for(const e of elements) {
        if(e.id) ids.set(e.id,(ids.get(e.id)||0)+1);
        if(e.tagName==='IMG' && e.complete && e.naturalWidth===0) add('broken_images',{...describe(e),source:(e.getAttribute('src')||'').slice(0,500)});
        const style=getComputedStyle(e), rect=e.getBoundingClientRect();
        if(style.display==='none' || style.visibility!=='visible') continue;
        const control=e.matches('button,a[href],input:not([type="hidden"]),select,textarea,[role="button"],[role="link"]');
        if(control && !name(e)) add('missing_accessible_names',describe(e));
        if(e.tagName==='IMG' && !e.hasAttribute('alt') && !name(e)) add('missing_accessible_names',describe(e));
        if(rect.width===0 || rect.height===0) continue;
        if(rect.left < -1 || rect.right > innerWidth+1) add('overflow_elements',describe(e));
        let directText=false;
        for(let i=0;i<Math.min(e.childNodes.length,20);i++) {
            if(e.childNodes[i].nodeType===Node.TEXT_NODE && e.childNodes[i].data.trim()) directText=true;
        }
        if(directText) add('contrast',result.contrast.length<cap?contrast(e,style,rect):null);
    }
    for(const [id,count] of ids) if(count>1) add('duplicate_ids',{id:id.slice(0,200),count});
    return result;
})