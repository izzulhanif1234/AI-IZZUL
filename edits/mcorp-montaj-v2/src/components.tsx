import React from 'react';
import {Video} from '@remotion/media';
import {
	AbsoluteFill,
	Easing,
	Img,
	interpolate,
	Sequence,
	staticFile,
	useCurrentFrame,
	useVideoConfig,
} from 'remotion';
import {C, CLAMP, EASE_IN_OUT, EASE_OUT, FONT} from './theme';

/* ------------------------------------------------------------------ */
/* Media                                                               */
/* ------------------------------------------------------------------ */

export type Shot = {
	src: string; // path dalam public/
	dur: number; // frame
	trim?: number; // frame dipotong di awal klip video
	kb?: 'in' | 'out' | 'left' | 'right';
	pos?: string; // objectPosition
	rate?: number; // kelajuan main video
};

const isVideo = (src: string) => src.endsWith('.mp4');

const ShotLayer: React.FC<{shot: Shot; total: number; fadeIn: number}> = ({
	shot,
	total,
	fadeIn,
}) => {
	const f = useCurrentFrame();
	const kb = shot.kb ?? 'in';
	const zoomFrom = kb === 'out' ? 1.16 : kb === 'in' ? 1.04 : 1.12;
	const zoomTo = kb === 'out' ? 1.04 : kb === 'in' ? 1.14 : 1.12;
	const xFrom = kb === 'left' ? 2.5 : kb === 'right' ? -2.5 : 0;
	const style: React.CSSProperties = {
		width: '100%',
		height: '100%',
		objectFit: 'cover',
		objectPosition: shot.pos ?? 'center',
		scale: String(interpolate(f, [0, total], [zoomFrom, zoomTo], CLAMP)),
		translate: `${interpolate(f, [0, total], [xFrom, -xFrom], CLAMP)}% 0`,
	};
	return (
		<AbsoluteFill
			style={{
				opacity: fadeIn
					? interpolate(f, [0, fadeIn], [0, 1], {...CLAMP, easing: EASE_IN_OUT})
					: 1,
				overflow: 'hidden',
			}}
		>
			{isVideo(shot.src) ? (
				<Video
					src={staticFile(shot.src)}
					muted
					trimBefore={shot.trim ?? 0}
					playbackRate={shot.rate ?? 1}
					style={style}
				/>
			) : (
				<Img src={staticFile(shot.src)} style={style} />
			)}
		</AbsoluteFill>
	);
};

/** Susunan shot berturutan dengan crossfade (fade=0 untuk potongan keras). */
export const ShotStack: React.FC<{shots: Shot[]; fade?: number}> = ({
	shots,
	fade = 12,
}) => {
	let start = 0;
	return (
		<AbsoluteFill style={{backgroundColor: C.navy}}>
			{shots.map((s, i) => {
				const from = start;
				start += s.dur;
				const isLast = i === shots.length - 1;
				const len = s.dur + (isLast ? 0 : fade);
				return (
					<Sequence key={i} from={from} durationInFrames={len} layout="absolute-fill">
						<ShotLayer shot={s} total={len} fadeIn={i === 0 ? 0 : fade} />
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};

/** Gradien korporat untuk kebolehbacaan teks. */
export const Grade: React.FC<{mode?: 'left' | 'center' | 'full'; strength?: number}> = ({
	mode = 'left',
	strength = 1,
}) => {
	const bg =
		mode === 'left'
			? `linear-gradient(90deg, rgba(10,18,56,${0.94 * strength}) 0%, rgba(10,18,56,${0.8 * strength}) 38%, rgba(10,18,56,${0.25 * strength}) 68%, rgba(10,18,56,0) 100%)`
			: mode === 'center'
				? `radial-gradient(ellipse at center, rgba(10,18,56,${0.82 * strength}) 0%, rgba(10,18,56,${0.6 * strength}) 55%, rgba(10,18,56,${0.85 * strength}) 100%)`
				: `rgba(10,18,56,${0.86 * strength})`;
	return (
		<>
			<AbsoluteFill style={{background: bg}} />
			<AbsoluteFill
				style={{
					background:
						'linear-gradient(0deg, rgba(5,10,35,0.85) 0%, rgba(5,10,35,0) 38%), linear-gradient(180deg, rgba(5,10,35,0.55) 0%, rgba(5,10,35,0) 22%)',
				}}
			/>
		</>
	);
};

/** Logo kecil putih di penjuru kanan atas (juga menutup watermark video asal). */
export const Bug: React.FC = () => {
	const f = useCurrentFrame();
	// Logo warna asal tanpa bekas; cahaya putih halus supaya jelas atas latar gelap
	const p = interpolate(f, [4, 20], [0, 1], {...CLAMP, easing: EASE_OUT});
	return (
		<div
			style={{
				position: 'absolute',
				top: 44,
				right: 56,
				width: 190,
				opacity: p,
				translate: `0 ${(1 - p) * -20}px`,
				filter:
					'drop-shadow(0 0 2px rgba(255,255,255,0.95)) drop-shadow(0 0 10px rgba(255,255,255,0.45))',
			}}
		>
			<Img src={staticFile('img/logo.png')} style={{width: '100%', display: 'block'}} />
		</div>
	);
};

/* ------------------------------------------------------------------ */
/* Typography                                                          */
/* ------------------------------------------------------------------ */

/** Teks naik dari bawah melalui topeng (mask reveal). */
export const Reveal: React.FC<{
	delay: number;
	dur?: number;
	children: React.ReactNode;
	style?: React.CSSProperties;
}> = ({delay, dur = 22, children, style}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + dur], [0, 1], {...CLAMP, easing: EASE_OUT});
	return (
		<div style={{overflow: 'hidden', paddingBottom: '0.08em', ...style}}>
			<div style={{translate: `0 ${(1 - p) * 115}%`, opacity: p > 0 ? 1 : 0}}>{children}</div>
		</div>
	);
};

/** Naik + pudar masuk (untuk kad & cip). */
export const Rise: React.FC<{
	delay: number;
	children: React.ReactNode;
	style?: React.CSSProperties;
	dist?: number;
}> = ({delay, children, style, dist = 40}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 20], [0, 1], {...CLAMP, easing: EASE_OUT});
	return (
		<div style={{opacity: p, translate: `0 ${(1 - p) * dist}px`, ...style}}>{children}</div>
	);
};

/** Bar merah yang melebar. */
export const RedBar: React.FC<{delay: number; width?: number; height?: number}> = ({
	delay,
	width = 140,
	height = 8,
}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 18], [0, 1], {...CLAMP, easing: EASE_OUT});
	return <div style={{width: width * p, height, backgroundColor: C.red}} />;
};

export const fmt = (n: number, decimals = 0) =>
	n.toLocaleString('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});

export const useCount = (to: number, delay: number, dur = 40) => {
	const f = useCurrentFrame();
	return interpolate(f, [delay, delay + dur], [0, to], {
		...CLAMP,
		easing: Easing.bezier(0.15, 0.85, 0.25, 1),
	});
};

/** Tag bahagian: "01 │ PROJEK PEMBANGUNAN" */
export const SectionTag: React.FC<{index?: string; label: string; delay?: number}> = ({
	index,
	label,
	delay = 4,
}) => {
	const f = useCurrentFrame();
	const lineH = interpolate(f, [delay, delay + 16], [0, 64], {...CLAMP, easing: EASE_OUT});
	return (
		<div style={{display: 'flex', alignItems: 'center', gap: 26, fontFamily: FONT}}>
			{index ? (
				<Reveal delay={delay}>
					<div
						style={{
							fontSize: 84,
							fontWeight: 900,
							color: C.red,
							lineHeight: 1,
						}}
					>
						{index}
					</div>
				</Reveal>
			) : null}
			<div style={{width: 5, height: lineH, backgroundColor: C.red}} />
			<Reveal delay={delay + 6}>
				<div
					style={{
						fontSize: 28,
						fontWeight: 700,
						letterSpacing: 7,
						color: C.mist,
						textTransform: 'uppercase',
					}}
				>
					{label}
				</div>
			</Reveal>
		</div>
	);
};

/* ------------------------------------------------------------------ */
/* Data elements                                                       */
/* ------------------------------------------------------------------ */

export type Stat =
	| {
			kind: 'num';
			to: number;
			decimals?: number;
			prefix?: string;
			suffix?: string;
			label: string;
	  }
	| {kind: 'ring'; pct: number; label: string}
	| {kind: 'text'; value: string; label: string};

const glass: React.CSSProperties = {
	background: 'linear-gradient(135deg, rgba(255,255,255,0.14), rgba(255,255,255,0.05))',
	border: '1px solid rgba(255,255,255,0.18)',
	borderLeft: `6px solid ${C.red}`,
	backdropFilter: 'blur(14px)',
	borderRadius: 6,
	padding: '26px 34px',
	fontFamily: FONT,
	color: C.white,
};

const NumValue: React.FC<{s: Extract<Stat, {kind: 'num'}>; delay: number}> = ({s, delay}) => {
	const v = useCount(s.to, delay, 42);
	return (
		<div style={{fontSize: 68, fontWeight: 800, lineHeight: 1, whiteSpace: 'nowrap'}}>
			{s.prefix ? <span style={{fontSize: 38, fontWeight: 700, marginRight: 6}}>{s.prefix}</span> : null}
			{fmt(v, s.decimals ?? 0)}
			{s.suffix ? <span style={{fontSize: 34, fontWeight: 700, marginLeft: 10}}>{s.suffix}</span> : null}
		</div>
	);
};

const Ring: React.FC<{pct: number; delay: number}> = ({pct, delay}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 45], [0, pct / 100], {
		...CLAMP,
		easing: Easing.bezier(0.15, 0.85, 0.25, 1),
	});
	const r = 52;
	const circ = 2 * Math.PI * r;
	return (
		<div style={{position: 'relative', width: 128, height: 128}}>
			<svg width={128} height={128} style={{rotate: '-90deg'}}>
				<circle cx={64} cy={64} r={r} stroke="rgba(255,255,255,0.18)" strokeWidth={12} fill="none" />
				<circle
					cx={64}
					cy={64}
					r={r}
					stroke={C.red}
					strokeWidth={12}
					fill="none"
					strokeDasharray={circ}
					strokeDashoffset={circ * (1 - p)}
					strokeLinecap="round"
				/>
			</svg>
			<div
				style={{
					position: 'absolute',
					inset: 0,
					display: 'flex',
					alignItems: 'center',
					justifyContent: 'center',
					fontSize: 34,
					fontWeight: 800,
				}}
			>
				{Math.round(p * 100)}%
			</div>
		</div>
	);
};

export const StatCard: React.FC<{s: Stat; delay: number}> = ({s, delay}) => (
	<Rise delay={delay} style={{...glass, display: 'flex', alignItems: 'center', gap: 26}}>
		{s.kind === 'ring' ? <Ring pct={s.pct} delay={delay + 4} /> : null}
		<div>
			{s.kind === 'num' ? <NumValue s={s} delay={delay + 4} /> : null}
			{s.kind === 'text' ? (
				<div style={{fontSize: 46, fontWeight: 800, lineHeight: 1.1}}>{s.value}</div>
			) : null}
			<div
				style={{
					fontSize: 26,
					fontWeight: 500,
					color: C.mist,
					marginTop: s.kind === 'ring' ? 0 : 12,
					maxWidth: s.kind === 'ring' ? 260 : 420,
					lineHeight: 1.3,
				}}
			>
				{s.label}
			</div>
		</div>
	</Rise>
);

export type CalDate = {d?: number; m: number; y: number};
export type Fact = {k: string; v: string; date?: CalDate};

const BULAN = ['JAN', 'FEB', 'MAC', 'APR', 'MEI', 'JUN', 'JUL', 'OGO', 'SEP', 'OKT', 'NOV', 'DIS'];

/** Ikon kalendar: terbalik masuk, kemudian hari/bulan "berselak" ke tarikh sebenar. */
export const Calendar: React.FC<{date: CalDate; delay: number; size?: number}> = ({date, delay, size = 124}) => {
	const f = useCurrentFrame();
	const flip = interpolate(f, [delay, delay + 14], [0, 1], {...CLAMP, easing: Easing.out(Easing.back(1.5))});
	const roll = interpolate(f, [delay + 6, delay + 26], [0, 1], {...CLAMP, easing: Easing.out(Easing.cubic)});
	const day = date.d ? Math.max(1, Math.round(1 + (date.d - 1) * roll)) : null;
	const monthIdx = date.d ? date.m - 1 : Math.round((date.m - 1) * roll);
	// "selak" kecil setiap kali nombor bertukar
	const tick = roll < 1 ? ((f - delay) % 3) / 3 : 0;
	const ring: React.CSSProperties = {
		position: 'absolute',
		top: -size * 0.07,
		width: size * 0.07,
		height: size * 0.2,
		borderRadius: size * 0.04,
		backgroundColor: C.navy2,
		border: '2px solid #fff',
	};
	return (
		<div style={{perspective: 900, width: size, flexShrink: 0}}>
			<div
				style={{
					position: 'relative',
					width: size,
					transformOrigin: 'top center',
					transform: `rotateX(${(1 - flip) * -95}deg)`,
					opacity: flip > 0 ? 1 : 0,
				}}
			>
				<div
					style={{
						borderRadius: size * 0.1,
						overflow: 'hidden',
						backgroundColor: C.white,
						boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
						fontFamily: FONT,
						textAlign: 'center',
					}}
				>
					<div
						style={{
							backgroundColor: C.red,
							color: C.white,
							fontSize: size * 0.2,
							fontWeight: 800,
							letterSpacing: size * 0.02,
							padding: `${size * 0.07}px 0 ${size * 0.05}px`,
						}}
					>
						{BULAN[monthIdx]}
					</div>
					<div style={{padding: `${size * 0.03}px 0 ${size * 0.07}px`, color: C.blue}}>
						{day !== null ? (
							<>
								<div
									style={{
										fontSize: size * 0.46,
										fontWeight: 900,
										lineHeight: 1.05,
										translate: `0 ${tick * -size * 0.04}px`,
									}}
								>
									{day}
								</div>
								<div style={{fontSize: size * 0.13, fontWeight: 700, color: '#6B7395'}}>{date.y}</div>
							</>
						) : (
							<div style={{fontSize: size * 0.3, fontWeight: 900, lineHeight: 1.5}}>{date.y}</div>
						)}
					</div>
				</div>
				<div style={{...ring, left: size * 0.25}} />
				<div style={{...ring, right: size * 0.25}} />
			</div>
		</div>
	);
};

/** Cip maklumat: kalendar (jika ada tarikh) + label + nilai. */
export const FactChip: React.FC<{fact: Fact; delay: number; maxW?: number}> = ({fact, delay, maxW = 560}) => (
	<div style={{display: 'flex', alignItems: 'center', gap: 28, fontFamily: FONT, color: C.white}}>
		{fact.date ? <Calendar date={fact.date} delay={delay} /> : null}
		<Rise delay={delay + 6} dist={20}>
			<div style={fact.date ? {} : {paddingLeft: 22, borderLeft: `3px solid ${C.red}`}}>
				<div style={{fontSize: 22, fontWeight: 700, letterSpacing: 4, color: C.mist, textTransform: 'uppercase'}}>
					{fact.k}
				</div>
				<div style={{fontSize: 36, fontWeight: 800, marginTop: 6, maxWidth: maxW, lineHeight: 1.2}}>{fact.v}</div>
			</div>
		</Rise>
	</div>
);

/** Garis masa mendatar: kalendar disambung garis merah. */
export const Timeline: React.FC<{items: Fact[]; delay: number}> = ({items, delay}) => {
	const f = useCurrentFrame();
	const gap = 26;
	return (
		<div style={{display: 'flex', alignItems: 'center', gap: 30}}>
			{items.map((it, i) => {
				const d = delay + i * gap;
				const lineP = interpolate(f, [d + 14, d + 30], [0, 1], {...CLAMP, easing: EASE_OUT});
				return (
					<React.Fragment key={i}>
						<FactChip fact={it} delay={d} maxW={480} />
						{i < items.length - 1 ? (
							<div style={{display: 'flex', alignItems: 'center', width: 110}}>
								<div style={{height: 4, width: 96 * lineP, backgroundColor: C.red}} />
								<div
									style={{
										width: 0,
										height: 0,
										borderTop: '10px solid transparent',
										borderBottom: '10px solid transparent',
										borderLeft: `14px solid ${C.red}`,
										opacity: lineP,
									}}
								/>
							</div>
						) : null}
					</React.Fragment>
				);
			})}
		</div>
	);
};

export const Pill: React.FC<{text: string; delay: number; dark?: boolean}> = ({text, delay, dark}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 14], [0, 1], {...CLAMP, easing: Easing.out(Easing.back(1.6))});
	return (
		<div
			style={{
				scale: String(0.7 + 0.3 * p),
				opacity: p,
				fontFamily: FONT,
				fontSize: 30,
				fontWeight: 700,
				color: dark ? C.navy : C.white,
				padding: '14px 30px',
				borderRadius: 999,
				border: `2px solid ${dark ? C.navy : 'rgba(255,255,255,0.7)'}`,
				background: dark ? 'transparent' : 'rgba(255,255,255,0.08)',
				whiteSpace: 'nowrap',
			}}
		>
			{text}
		</div>
	);
};

/* ------------------------------------------------------------------ */
/* Transition overlay                                                   */
/* ------------------------------------------------------------------ */

/** Sapuan serong merah + biru tua (menutup titik potong). */
export const Swipe: React.FC = () => {
	const f = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const x = interpolate(f, [0, durationInFrames], [-175, 175], {...CLAMP, easing: EASE_IN_OUT});
	return (
		<AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none'}}>
			<div
				style={{
					position: 'absolute',
					top: '-20%',
					height: '140%',
					left: `${x - 25}%`,
					width: '150%',
					display: 'flex',
					transform: 'skewX(-18deg)',
				}}
			>
				<div style={{width: '5%', backgroundColor: C.red}} />
				<div style={{width: '2%', backgroundColor: C.white}} />
				<div style={{width: '86%', backgroundColor: C.navy}} />
				<div style={{width: '2%', backgroundColor: C.white}} />
				<div style={{width: '5%', backgroundColor: C.red}} />
			</div>
		</AbsoluteFill>
	);
};
