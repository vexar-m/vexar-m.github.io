export interface Link {type:string; label:string; url:string}
export interface Update {date:string|null; version:string|null; note:string; filename?:string; relatedPublication?:boolean}
export interface Mod {id:number; title:string; category:string; description:string|null; publication_details:string; version:string|null; author:string|null; developer:string|null; team:string|null; status:string|null; platforms:string|null; language:string|null; engine:string|null; compatibility:string|null; tags:string[]; links:Link[]; published_at:string; updated_at:string; images:string[]; updates:Update[]; notes?:string[]; related_ids?:number[]}
export const categories:Record<string,string>={oneshot_mod:'Моды OneShot',fan_game:'Фан-игры',crossover_mod:'Кроссоверы',oneshot_translation:'Русификаторы',port_or_remake:'Порты и ремейки',modding_tool_or_patch:'Инструменты и патчи',other_game_mod:'Моды других игр',other_game_translation:'Переводы других игр'};
export const base=import.meta.env.BASE_URL;
export const formatDate=(date:string)=>new Intl.DateTimeFormat('ru-RU',{day:'numeric',month:'short',year:'numeric',timeZone:'Europe/Minsk'}).format(new Date(date));
export const creator=(m:Mod)=>[m.author,m.developer,m.team].filter(Boolean).filter((v,i,a)=>a.indexOf(v)===i).join(', ');
export const version=(m:Mod)=>m.version || m.updates.filter(u=>u.version&&!u.relatedPublication).at(-1)?.version || '';
export const route=(path='')=>`${base}#/${path}`;
export function safeLink(url:string){try{const u=new URL(url);return ['http:','https:'].includes(u.protocol)&&!/(^|\.)(t\.me|telegram\.me|telegram\.org|discord\.com|discord\.gg|x\.com|twitter\.com|vk\.com|vk\.ru|reddit\.com|t\.co)$/.test(u.hostname)}catch{return false}}
