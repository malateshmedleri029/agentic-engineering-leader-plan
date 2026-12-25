// Lesson thumbnails
const PIC={"graduation-cap": "<path d=\"M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z\"/><path d=\"M22 10v6\"/><path d=\"M6 12.5V16a6 3 0 0 0 12 0v-3.5\"/>", "split": "<path d=\"M16 3h5v5\"/><path d=\"M8 3H3v5\"/><path d=\"M12 22v-8.3a4 4 0 0 0-1.172-2.872L3 3\"/><path d=\"m15 9 6-6\"/>"};
// Each lesson has its own rendered scene in thumbs/. Objects: Microsoft Fluent Emoji 3D, MIT license, https://github.com/microsoft/fluentui-emoji
const TINT=[["#1d2fa8","#9db8ff"],["#056b66","#7fe8d6"],["#6a1fb3","#dcb3ff"],["#a83210","#ffbd96"],["#0a5a94","#93d5ff"],["#9c1450","#ffacc8"],["#2f6b12","#bdeb93"],["#8a5a00","#ffd97a"],["#3b2a9e","#c3b8ff"],["#0c5f3a","#8fefb9"],["#8f1f1f","#ffb0a8"],["#27406b","#b5cbf2"]],TI=[0,2,5,1,4,6,3,9,8,7,10,3,1,11,0,5,2,4,8,9,6,11,7,0,1,10,3,2,6,5,7,4,8,10,11,9,0,3,5,1,4,2,6,7,10,8,9,11,0,2,1,3,4,5,8,6,9,11,7,10,0,1,2,4,3,5,6,8,9,1,7,10,11,0,3,2,4,5,8,6,7,9,10,11,3,0,1,2,4,8,5,11,0,6,9,7,1,4,8,2,10,3,9,11,5,6,0,1,2,4,7,10,3,5,6,7,9,8,10,11,3,0,1,4,2,5,6,9,8,7,11,0,10,1,4,8,2,9,3,6,5,7,10,11,3,0,2,1,4,8,9,6,5,7,11,0,1,10,3,5,4,6,2,7,9,8,11,10,3,0,1,5,4,6,8,2,7,9,1,11,10,0,2,6,4,9,3,5,8,7,10,3,11,0,1,2,4,8,5,7,10,6,9,3,11,0,1,2,5,4,6,9,7,8,10,11,0];
const dayPal=i=>[TINT[TI[i]][0],TINT[TI[i]][1],TINT[TI[i]][1]];
// Eight sheets of 28 scenes, four across and seven down.
const cov=(i,c="")=>{const k=i%28;return`<span class="art sp${c}" aria-hidden="true" style="background-image:url(thumbs/${i/28|0}.webp);background-position:${k%4/3*100}% ${(k>>2)/6*100}%"></span>`};
const covs=i=>cov(i," sm3");
Object.assign(IC,{about:PIC["graduation-cap"],why:PIC.split});
