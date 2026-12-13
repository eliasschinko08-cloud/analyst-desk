import fs from 'fs';import {geoNaturalEarth1,geoPath} from 'd3-geo';import {feature} from 'topojson-client';
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-110m.json'));
const fc=feature(topo,topo.objects.countries);
fc.features=fc.features.filter(f=>f.properties.name!=='Antarctica');
const W=960,H=470;const pr=geoNaturalEarth1().fitExtent([[4,4],[W-4,H-4]],fc);const gp=geoPath(pr).digits(1);
const out={quelle:'Natural Earth 1:110m (Public Domain) über world-atlas 2.0.2 (ISC), Projektion Natural Earth I',w:W,h:H,laender:fc.features.map(f=>({id:f.id||'',n:f.properties.name,d:gp(f)})).filter(x=>x.d)};
out.punkte={'344':{n:'Hong Kong',xy:pr([114.17,22.32]).map(v=>+v.toFixed(1))},'702':{n:'Singapore',xy:pr([103.82,1.35]).map(v=>+v.toFixed(1))}};
fs.writeFileSync('/home/user/analyst-desk/app/desk/weltkarte.json',JSON.stringify(out));
console.log(out.laender.length,fs.statSync('/home/user/analyst-desk/app/desk/weltkarte.json').size);
