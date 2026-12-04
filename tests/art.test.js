import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { portrait, umbrella, symbols } from '../dist/art.js';
async function asset(file) {
  const buf=await readFile(new URL('../dist/assets/'+file,import.meta.url));
  assert.equal(buf.toString('ascii',0,4),'RIFF');assert.equal(buf.toString('ascii',8,12),'WEBP');
  assert.equal(buf.readUInt32LE(4),buf.length-8);
  return buf;
}
test('all 14 original runtime plates and sprites are valid WebP and fit a 460 KB artwork budget',async()=>{
  const files=['v5-alley.webp','v5-alley-phone.webp','v5-hero.webp',...Array.from({length:7},(_,i)=>'v5-patron-'+i+'.webp'),...Array.from({length:4},(_,i)=>'v5-umbrella-'+i+'.webp')];
  const all=await Promise.all(files.map(asset));assert.ok(all.reduce((n,b)=>n+b.length,0)<460_000);
  assert.equal(new Set(all.map(b=>b.toString('base64'))).size,14);
});
test('each available design maps to its own sprite, each shelf item has a separate shape',()=>{
  for(let i=0;i<7;i++)assert.ok(portrait({design:i}).includes('v5-patron-'+i+'.webp'));
  for(let i=0;i<4;i++)assert.ok(umbrella(i).includes('v5-umbrella-'+i+'.webp'));
  assert.equal(new Set(symbols).size,4);
});
test('home and mobile alley use lightweight local art, not mockup or external assets',async()=>{
 const index=await readFile(new URL('../dist/index.html',import.meta.url),'utf8');
 assert.ok(index.includes('./assets/v5-hero.webp'));assert.ok(index.includes('./assets/v5-alley-phone.webp'));
 assert.equal(/(?:src|href)\s*=\s*"https?:\/\//.test(index),false);
});
