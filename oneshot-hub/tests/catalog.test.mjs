import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8').replace(/^\uFEFF/,''));
const sourcePath=new URL('../../../website-private-backup-2026-12-31/oneshot_mods.json',import.meta.url);const source=existsSync(sourcePath)?JSON.parse(readFileSync(sourcePath,'utf8').replace(/^\uFEFF/,'')):null;const catalog=read('../public/assets/catalog.json');
test('all records, matching dates and titles',()=>{assert.equal(catalog.length,119);assert.equal(new Set(catalog.map(x=>x.id)).size,119);for(const original of source?.items||[]){const m=catalog.find(x=>x.id===original.id);assert.equal(m.title,original.title);assert.equal(m.published_at,original.published_at)}});
test('all cover paths exist and are local',()=>{assert.equal(catalog.filter(x=>x.images.length).length,114);for(const m of catalog)for(const path of m.images){assert.match(path,/^assets\/covers\/\d+-\d+\.jpg$/);assert.ok(existsSync(new URL('../public/'+path,import.meta.url)))}});
test('public links are unique, valid and free of social destinations',()=>{for(const m of catalog){assert.equal(new Set(m.links.map(l=>l.url)).size,m.links.length);for(const l of m.links){const u=new URL(l.url);assert.ok(['http:','https:'].includes(u.protocol));assert.doesNotMatch(u.hostname,/(^|\.)(t\.me|telegram\.me|discord\.com|x\.com|vk\.com|vk\.ru|reddit\.com|t\.co)$/)}}});
test('update dates and related publication IDs are valid',()=>{for(const m of catalog){assert.ok(Date.parse(m.updated_at)>=Date.parse(m.published_at));for(const id of m.related_ids||[])assert.ok(catalog.some(x=>x.id===id));for(const u of m.updates)assert.ok(u.date&&Number.isFinite(Date.parse(u.date)))}});
