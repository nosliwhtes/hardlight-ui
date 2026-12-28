# JSONL inputs only. blood-anything records each original response twice.
def record($tool): {input: ({tool:$tool,args:.}|tojson)};
(
 ({}, {topic:"atlas"}, {topic:"style"}, {topic:"style",style:"no-such-id"}, {topic:"no-such-topic"}, {topic:"../../etc"},
 (["workflow","navigation","states","typography","color","motion","review","systems","browser","layout","platform","performance"][]|{topic:.}),
 ($atlas[0].styles[]|{topic:"style",style:.id}))|record("reference")
),
(
 ($fixed[],{brief:"  Keep 亜 and 👋\n"}, {brief:" "}, {brief:"Hello",context:{bad:1}}, {brief:"H",styles:[]}, {brief:"H",authority:"other"},
 {brief:"Hello",styles:["quiet-craft","quiet-craft"]}, {brief:"A",styles:["wayfinding"],context:{audience:("é"*2000)}},
 {brief:"B",context:{tasks:["x"*1001]}}, {brief:"A",context:{content:[1]}}, {brief:"C",surface:"bad"},
 (["product","marketing","reading","commerce","portfolio"][] | {brief:"Which form?",surface:.,authority:"extension",context:{tasks:["Edit one entry"]}}))|record("direction")
),
(
 ([],null,[{}],[true],[{foreground:"#000",background:"#fff",role:"ui"}],[{foreground:"#000000",background:"#000000",role:"text",label:"Same"}],
 [{foreground:"#777",background:"#fff",role:"text"}],[{foreground:"#070707",background:"#777777",role:"text"}],[{foreground:"#1234",background:"#fff",role:"ui"}],
 [{foreground:"#abc",background:"#bad",role:"text",label:false}],[{foreground:"#abc",background:"#bad",role:true}])|{pairs:.}|record("contrast")
),
(
 ($nav[0][],{pages:[{id:"a",label:"A",links:[]}],tasks:[]},
 {pages:[{id:"a",label:"A",links:[{to:"b",label:"next"},{to:"c",label:"next"}]},{id:"b",label:"B",links:[]}],tasks:[{name:"Leave",start:"a",goal:"b",max_steps:0}]},
 {pages:[{id:"a",label:"A",links:[]},{id:"b",label:"B",links:[]}],tasks:[{name:"Impossible",start:"a",goal:"b"}]} )|record("navigation")
)
