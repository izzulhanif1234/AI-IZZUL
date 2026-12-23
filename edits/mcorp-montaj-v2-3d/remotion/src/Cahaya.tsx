// Cahaya emas: watak yang membawa cerita. p(t) = laluan dalam piksel, t dalam saat.
import React, {useLayoutEffect, useRef} from 'react';
import {useCurrentFrame, useVideoConfig, random} from 'remotion';
export type Laluan = (t: number) => [number, number];
export const Cahaya: React.FC<{p: Laluan; besar?: number; ekor?: number}> = ({p, besar = 1, ekor = 1.1}) => {
  const ref = useRef<HTMLCanvasElement>(null), t = useCurrentFrame()/useVideoConfig().fps;
  useLayoutEffect(() => {
    const x = ref.current!.getContext('2d')!; x.clearRect(0, 0, 1920, 1080); x.globalCompositeOperation = 'lighter';
    const bulat = (X: number, Y: number, r: number, a: number, c: string) => { const q = x.createRadialGradient(X, Y, 0, X, Y, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(.35, `rgba(${c},${a*.32})`); q.addColorStop(1, `rgba(${c},0)`); x.fillStyle = q; x.fillRect(X-r, Y-r, 2*r, 2*r); };
    for (let i = 90; i > 0; i--) { const u = i/90, [X, Y] = p(t-u*ekor*.55); bulat(X, Y, (15*(1-u)+2)*besar, .30*(1-u)**1.5, '255,170,70'); }
    for (let i = 0; i < 420; i++) { const hayat = ekor*(.4+.7*random('h'+i)), k = (random('m'+i)*hayat+t*1)%hayat, u = k/hayat, [X, Y] = p(t-k), s = (6+k*70)*besar, a = random('a'+i)*6.283, d = Math.sqrt(random('d'+i));
      const r = (1.1+2.2*random('r'+i))*besar*(1-u*.5); bulat(X+Math.cos(a)*d*s, Y+Math.sin(a)*d*s*.7+k*k*60, r*2.2, .95*(1-u)*(.5+.5*random('t'+i)), i%4 ? '255,150,50' : '255,225,170'); }
    const [X, Y] = p(t); bulat(X, Y, 230*besar, .30, '255,130,35'); bulat(X, Y, 62*besar, .85, '255,185,90'); bulat(X, Y, 20*besar, 1, '255,250,230');
    const q = x.createLinearGradient(X-260*besar, 0, X+260*besar, 0); q.addColorStop(0, 'rgba(255,180,90,0)'); q.addColorStop(.5, 'rgba(255,225,170,.75)'); q.addColorStop(1, 'rgba(255,180,90,0)'); x.fillStyle = q; x.fillRect(X-260*besar, Y-1.2, 520*besar, 2.4);
  });
  return <canvas ref={ref} width={1920} height={1080} style={{position: 'absolute', inset: 0, mixBlendMode: 'screen'}} />;
};
