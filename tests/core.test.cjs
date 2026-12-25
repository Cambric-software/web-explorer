const test=require('node:test');
const assert=require('node:assert/strict');
const {matches}=require('../docs/core.js');

const site={
  url:'https://example.test',
  title:'Example Garden',
  description:'A small creative project.',
  category:'Creative',
  first_seen:2001,
  lang:'en',
  vibes:['calm','handmade'],
  tech:['Hand-coded'],
  feed_url:'https://example.test/feed.xml',
  last_tended:new Date().toISOString().slice(0,7)
};

test('browse filters match vibe and technology tags',()=>{
  assert.equal(matches(site,{vibe:'calm',tech:'Hand-coded'}),true);
  assert.equal(matches(site,{vibe:'playful'}),false);
  assert.equal(matches(site,{tech:'WordPress'}),false);
});

test('feed filter distinguishes sites with and without a feed',()=>{
  assert.equal(matches(site,{feed:'has'}),true);
  assert.equal(matches(site,{feed:'none'}),false);
  assert.equal(matches({...site,feed_url:''},{feed:'none'}),true);
});

test('freshness filter includes recent tended dates and treats missing dates as unknown',()=>{
  assert.equal(matches(site,{freshness:'365'}),true);
  assert.equal(matches({...site,last_tended:'2020-01'},{freshness:'stale'}),true);
  assert.equal(matches({...site,last_tended:undefined},{freshness:'stale'}),true);
  assert.equal(matches({...site,last_tended:'2020-01'},{freshness:'90'}),false);
});
