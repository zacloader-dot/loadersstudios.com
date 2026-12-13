/* Loaders Lab - local title rules. Last updated 13.12.2026.
   Edit the plain word lists below. One space or newline separates entries.
   Use lower case, plain letters. No network, telemetry or user storage. */
(function installLabTitles() {
  'use strict';
  // Stems catch joined words. Keep short, ambiguous words in the whole-word list.
  const stems = `
    motherfuck fuck fukker fukk phuck fcking fuckin bullshit horseshit shithead
    dickhead cockhead cocksuck pussylick wanker asshol arsehol bitchface
    nigger nigga niggah nigerz faggot faggit fagot kikehead chinkhead
    wetback spastic retard tranny shemale whitepower heilhitler
    porn xvideo hentai sexting cybersex
    blowjob handjob rimjob deepthroat gangbang fingering
    cumshot creampie pussy dildo vibrator buttplug
    orgasm bdsm masturbation masturbate onlyfans redtube sexchat phonesex
    sexcam sextape sexvideo sexpic sexytime nudes sendnude nakedpic
    boobies titsout titties bigtits analsex
  `.trim().split(/\s+/);
  const whole = `
    shit shitty shits shite shitter bollocks sodoff prick pricks crap
    fuk fuking fck feck fucker cunt cunts twat twats bitch bitches
    bastard bastards wank wankers piss pissed pisshead pissflaps
    asses arse arses slag slags slut sluts whore whores skank thot
    fag fags dyke dykes queerbait homo homos spic spics chink chinks
    kike kikes paki pakis gook gooks negro negroid wog wogs
    crip mong mongoloid nazi nazis spaz spazz tard trannies
    raghead towelhead poof poofter lesbo beaner redskin sandnigger
    sex sexy sexual sexually nsfw nude nudity naked striptease horny
    anal anus oral cunnilingus cum cumming jizz semen sperm
    penis penises vagina vaginal vulva clit clitoris ballsack scrotum
    dick dicks cock cocks tits tit boobs boob nipple nipples boner
    nutjob doggystyle dogging rape rapist incest bestiality
    paedo pedo paedophile pedophile grooming
  `.trim().split(/\s+/);
  const shortDomains = `com net org co io xyz uk us au ca me tv ly to gg ai edu gov
    biz info app dev games game online shop site link de fr ru cn eu es it in id
    nl ie nz cc pw zip pro live tech fun club space social world cloud click top
    mobi tel page name one at ch be jp se pl br za tk gl fm ws so is
    ge cy lol travel vip store house art digital media agency cafe london today
    website tips guru team bank win tools zone work rocks design land`.trim().split(/\s+/);
  const limit = 32;
  const message = 'Please try another title. Keep it friendly and leave out contact details and links.';
  const similar = {
    'а':'a','α':'a','ɑ':'a','в':'b','β':'b','с':'c','ϲ':'c','ԁ':'d','е':'e','ε':'e',
    'ё':'e','ƒ':'f','ɡ':'g','һ':'h','н':'h','і':'i','ι':'i','ı':'i','ӏ':'i','ј':'j',
    'κ':'k','к':'k','м':'m','ո':'n','η':'n','п':'n','о':'o','ο':'o','р':'p','ρ':'p',
    'ѕ':'s','τ':'t','т':'t','υ':'u','ս':'u','ν':'v','ѵ':'v','ѡ':'w','х':'x','χ':'x',
    'у':'y','γ':'y','ʏ':'y','ᴜ':'u','ß':'ss','æ':'ae','ø':'o','ł':'l'
  };
  const swaps={'0':'o','1':'i','2':'z','3':'e','4':'a','5':'s','6':'g','7':'t','8':'b','9':'g','@':'a','$':'s','!':'i','|':'i','+':'t'};
  function fold(s){
    return Array.from(s.normalize('NFKD').toLowerCase().replace(/[\p{M}\p{Cf}]/gu,''),c=>similar[c]||c).join('');
  }
  const squeeze=s=>s.replace(/([a-z])\1+/g,'$1');
  const tokens=s=>s.match(/[a-z]+/g)||[];
  const wordSet=new Set(whole.map(squeeze));
  const roots=[...new Set(stems.map(squeeze))];
  function blocked(s){
    if(/(?:^|[^a-z])(?:a+[^a-z]*s[^a-z]*s+|x[^a-z]*x[^a-z]*x+|c[^a-z]*o[^a-z]*o+[^a-z]*ns?)(?:$|[^a-z])/.test(s))return true;
    const chunks=tokens(s);
    const joined=squeeze(chunks.join(''));
    if(roots.some(t=>joined.includes(t)))return true;
    // Check complete tokens, including any consecutive run of split tokens.
    for(let i=0;i<chunks.length;i++){
      let run='';
      for(let j=i;j<chunks.length;j++){
        run=squeeze(run+chunks[j]);if(run.length>18)break;
        if(wordSet.has(run))return true;
      }
    }
    return false;
  }
  function contact(s){
    const flat=s.replace(/\s+/g,'');
    const digits=s.match(/\p{Nd}/gu)||[];
    if(digits.length>=7)return true;
    if(digits.length>=5 && /(?:\+|tel|call|phone|text|whats?app|sms)/.test(s))return true;
    if(digits.length>=4 && (s.replace(/[oil]/g,'1').match(/[0-9]/g)||[]).length>=7 && /[\doil][\doil\s().+\-]{6,}/i.test(s))return true;
    if(/(?:h[tx]{2}ps?|ftp|mailto|tel|sms|data|javascript)\s*[:/]|www[.\s:/]|\/\/\w/.test(flat))return true;
    const dots=s.replace(/[。｡•·]/g,'.').replace(/[\[(]\s*(?:dot|\.)\s*[\])]/g,'.').replace(/\bdot\b/g,'.');
    const normal=dots.replace(/[\[(]\s*at\s*[\])]/g,'@').replace(/\s+at\s+(?=\S+\s*\.)/g,'@').replace(/\s+/g,'');
    if(/[\p{L}\d_%+-]@[\p{L}\d._-]+[\p{L}\d]/u.test(normal))return true;
    if(/(?:^|\s)@[\p{L}\d_]{2,}/u.test(dots))return true;
    if(/[\p{L}\d-]\.[\p{L}]{2,24}(?:$|[^\p{L}])/u.test(dots))return true;
    if(/(?:\d+\.){3}\d+/.test(normal))return true;
    const spaced=dots.replace(/\s/g,'').replace(/[01]/g,c=>c==='0'?'o':'i');
    return shortDomains.some(t=>spaced.includes('.'+t) && new RegExp('[a-z0-9-]\\.'+t+'(?:$|[^a-z])').test(spaced));
  }
  function valid(raw){
    if(typeof raw!=='string'||!raw.trim()||raw.length>limit||/[\p{Cc}\p{Cf}<>]/u.test(raw))return false;
    const text=fold(raw);
    if(contact(text))return false;
    const leet=text.replace(/[0-9@$!|+]/g,c=>swaps[c]);
    const variants=new Set([text,leet,leet.replace(/l/g,'i'),text.replace(/[0-9@$!|+]/g,c=>c==='1'?'l':swaps[c])]);
    for(const v of variants)if(blocked(v))return false;
    return true;
  }
  globalThis.LabTitles=Object.freeze({
    valid,limit,message,
    safe:(value,fallback='My challenge')=>valid(value)?value.trim():fallback,
    // Self-contained game exports carry the same rules even when opened offline.
    standalone:()=> '('+installLabTitles.toString()+')();'
  });
})();
