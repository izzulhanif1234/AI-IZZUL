import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {
	Bug,
	FactChip,
	fmt,
	Grade,
	Pill,
	Reveal,
	RedBar,
	Rise,
	SectionTag,
	Shot,
	ShotStack,
	useCount,
} from '../components';
import {C, CLAMP, EASE_OUT, FONT} from '../theme';

/* ================================================================== */
/* HOOK (6s): "2026." → montaj laju + kaunter → cop sasaran             */
/* ================================================================== */

const HOOK_SHOTS: Shot[] = [
	{src: 'clips/mip_port.mp4', dur: 13, trim: 20, kb: 'out'},
	{src: 'clips/faix_arch.mp4', dur: 13, kb: 'out'},
	{src: 'clips/maya_aerial.mp4', dur: 13, kb: 'out'},
	{src: 'clips/geo_boat.mp4', dur: 13, kb: 'out'},
	{src: 'clips/mip_train.mp4', dur: 13, kb: 'out'},
	{src: 'img/gtp_ribbon.jpg', dur: 13, kb: 'out'},
	{src: 'clips/karn_entrance.mp4', dur: 13, kb: 'out'},
	{src: 'clips/mip_aerial.mp4', dur: 60, kb: 'in'},
];

export const Hook: React.FC = () => {
	const f = useCurrentFrame();
	// Fasa 1: "2026."
	const yearIn = interpolate(f, [0, 14], [0, 1], {...CLAMP, easing: EASE_OUT});
	const yearOut = interpolate(f, [30, 38], [1, 0], CLAMP);
	const flash = interpolate(f, [34, 37, 44], [0, 0.9, 0], CLAMP);
	// Fasa 3: cop
	const stampP = interpolate(f, [128, 136], [0, 1], {...CLAMP, easing: Easing.out(Easing.back(1.4))});
	const shake = f >= 136 && f < 150 ? Math.sin(f * 2.7) * (150 - f) * 0.9 : 0;
	const counter = useCount(1081.5, 44, 80);

	return (
		<AbsoluteFill style={{backgroundColor: '#000', fontFamily: FONT, color: C.white}}>
			{/* Montaj laju */}
			<AbsoluteFill style={{translate: `${shake}px ${shake * 0.6}px`}}>
				<Sequence from={36} layout="absolute-fill">
					<ShotStack shots={HOOK_SHOTS} fade={0} />
					<Grade mode="center" strength={0.95} />
				</Sequence>
			</AbsoluteFill>

			{/* "2026." */}
			<AbsoluteFill
				style={{
					justifyContent: 'center',
					alignItems: 'center',
					opacity: yearOut,
				}}
			>
				<div
					style={{
						fontSize: 300,
						fontWeight: 900,
						letterSpacing: interpolate(yearIn, [0, 1], [60, -6]),
						scale: String(interpolate(yearIn, [0, 1], [1.5, 1])),
						filter: `blur(${(1 - yearIn) * 24}px)`,
						opacity: yearIn,
						lineHeight: 1,
					}}
				>
					2026<span style={{color: C.red}}>.</span>
				</div>
				<div style={{marginTop: 26}}>
					<RedBar delay={8} width={420} height={10} />
				</div>
			</AbsoluteFill>

			{/* Kaunter nilai aset */}
			{f >= 38 ? (
				<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', translate: `${shake}px 0`}}>
					<Reveal delay={40}>
						<div style={{fontSize: 40, fontWeight: 700, letterSpacing: 14, color: C.mist}}>
							NILAI ASET MCORP
						</div>
					</Reveal>
					<Rise delay={42} dist={30}>
						<div
							style={{
								fontSize: 210,
								fontWeight: 900,
								lineHeight: 1.05,
								letterSpacing: -4,
								textShadow: '0 10px 50px rgba(0,0,0,0.5)',
								fontVariantNumeric: 'tabular-nums',
							}}
						>
							<span style={{fontSize: 110, marginRight: 14}}>RM</span>
							{fmt(counter, 1)}
							<span style={{fontSize: 90, marginLeft: 22}}>JUTA</span>
						</div>
					</Rise>
					<Reveal delay={96}>
						<div style={{fontSize: 34, fontWeight: 600, color: C.mist}}>Sehingga 31 Oktober 2026</div>
					</Reveal>
					<div
						style={{
							marginTop: 40,
							opacity: stampP > 0 ? 1 : 0,
							scale: String(interpolate(stampP, [0, 1], [2.2, 1])),
							rotate: '-2deg',
							backgroundColor: C.red,
							padding: '18px 44px',
							fontSize: 52,
							fontWeight: 900,
							letterSpacing: 3,
							boxShadow: '0 20px 60px rgba(237,28,36,0.45)',
						}}
					>
						✓ MELEPASI SASARAN RM1 BILION
					</div>
				</AbsoluteFill>
			) : null}

			<AbsoluteFill style={{backgroundColor: C.white, opacity: flash}} />
		</AbsoluteFill>
	);
};

/* ================================================================== */
/* TAJUK (4s)                                                          */
/* ================================================================== */

/** Garisan merah yang melintas (gema jalur pada logo). */
const EdgeLine: React.FC<{delay: number; top?: number; bottom?: number; fromRight?: boolean}> = ({delay, top, bottom, fromRight}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 30], [0, 100], {...CLAMP, easing: EASE_OUT});
	return (
		<div
			style={{
				position: 'absolute',
				top,
				bottom,
				[fromRight ? 'right' : 'left']: 0,
				width: `${p}%`,
				display: 'flex',
				flexDirection: 'column',
				gap: 10,
			}}
		>
			{[0, 1, 2].map((i) => (
				<div key={i} style={{height: 6, backgroundColor: C.red, opacity: 1 - i * 0.25}} />
			))}
		</div>
	);
};

export const TitleCard: React.FC = () => {
	const f = useCurrentFrame();
	const logoP = interpolate(f, [6, 34], [0, 1], {...CLAMP, easing: EASE_OUT});
	const drift = interpolate(f, [0, 120], [1, 1.04], CLAMP);
	return (
		<AbsoluteFill
			style={{
				fontFamily: FONT,
				background: 'radial-gradient(ellipse at center, #FFFFFF 0%, #FFFFFF 45%, #E6EAF4 100%)',
			}}
		>
			<EdgeLine delay={4} top={70} />
			<EdgeLine delay={10} bottom={70} fromRight />
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', scale: String(drift)}}>
				<div
					style={{
						width: 560,
						opacity: logoP,
						scale: String(interpolate(logoP, [0, 1], [0.85, 1])),
						clipPath: `inset(${(1 - logoP) * 100}% 0 0 0)`,
					}}
				>
					<Img src={staticFile('img/logo.png')} style={{width: '100%'}} />
				</div>
				<Reveal delay={34} style={{marginTop: 54}}>
					<div style={{fontSize: 110, fontWeight: 900, letterSpacing: 4, lineHeight: 1, color: C.blue}}>
						PENCAPAIAN UTAMA
					</div>
				</Reveal>
				<div style={{marginTop: 22}}>
					<RedBar delay={44} width={220} height={8} />
				</div>
				<Reveal delay={48} style={{marginTop: 22}}>
					<div style={{fontSize: 40, fontWeight: 700, letterSpacing: 16, color: '#4A5178'}}>
						PERBADANAN MELAKA <span style={{color: C.red}}>•</span> 2026
					</div>
				</Reveal>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

/* ================================================================== */
/* NILAI ASET (9s) — carta bar mendatar                                 */
/* ================================================================== */

const MAX = 1100; // skala paksi (RM juta)

const Bar: React.FC<{year: string; value: number; delay: number; hi?: boolean}> = ({year, value, delay, hi}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 50], [0, 1], {...CLAMP, easing: Easing.bezier(0.15, 0.85, 0.25, 1)});
	const W = 1180;
	return (
		<div style={{display: 'flex', alignItems: 'center', gap: 30}}>
			<div style={{width: 120, fontSize: 44, fontWeight: 800, color: hi ? C.white : C.mist}}>{year}</div>
			<div style={{position: 'relative', width: W, height: 84}}>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: 0,
						bottom: 0,
						width: (W * value * p) / MAX,
						background: hi ? `linear-gradient(90deg, #B5121B, ${C.red})` : 'rgba(201,209,230,0.45)',
						borderRadius: 4,
					}}
				/>
				<div
					style={{
						position: 'absolute',
						left: (W * value * p) / MAX + 22,
						top: 0,
						bottom: 0,
						display: 'flex',
						alignItems: 'center',
						fontSize: 44,
						fontWeight: 800,
						whiteSpace: 'nowrap',
						opacity: interpolate(f, [delay + 6, delay + 16], [0, 1], CLAMP),
					}}
				>
					RM{fmt(value * p, value % 1 ? 1 : 0)} juta
				</div>
			</div>
		</div>
	);
};

export const AssetScene: React.FC = () => {
	const f = useCurrentFrame();
	const targetP = interpolate(f, [40, 60], [0, 1], {...CLAMP, easing: EASE_OUT});
	const W = 1180;
	const targetX = 150 + (W * 1000) / MAX;
	return (
		<AbsoluteFill style={{fontFamily: FONT, color: C.white}}>
			<ShotStack shots={[{src: 'img/faix_ext.jpg', dur: 300, kb: 'right'}]} />
			<Grade mode="full" />
			<Bug />
			<div style={{position: 'absolute', left: 120, top: 96}}>
				<SectionTag label="Prestasi Aset" />
				<Reveal delay={14} style={{marginTop: 34}}>
					<div style={{fontSize: 96, fontWeight: 900, lineHeight: 1.02}}>NILAI ASET TANAH</div>
				</Reveal>
				<Reveal delay={20}>
					<div style={{fontSize: 96, fontWeight: 900, lineHeight: 1.02}}>& BANGUNAN</div>
				</Reveal>
				<div style={{marginTop: 22}}>
					<RedBar delay={28} width={160} />
				</div>
				<div style={{marginTop: 34}}>
					<FactChip fact={{k: 'Data sehingga', v: '31 Oktober 2026', date: {d: 31, m: 10, y: 2026}}} delay={34} />
				</div>
			</div>

			<div style={{position: 'absolute', left: 120, bottom: 150, display: 'flex', flexDirection: 'column', gap: 34}}>
				<Bar year="2025" value={1053} delay={50} />
				<Bar year="2026" value={1081.5} delay={66} hi />
				{/* garis sasaran */}
				<div
					style={{
						position: 'absolute',
						left: targetX,
						top: -70,
						bottom: -20,
						width: 0,
						borderLeft: '3px dashed rgba(255,255,255,0.9)',
						opacity: targetP,
						scale: `1 ${targetP}`,
						transformOrigin: 'top',
					}}
				/>
				<div
					style={{
						position: 'absolute',
						left: targetX - 250,
						top: -110,
						width: 500,
						textAlign: 'center',
						fontSize: 24,
						fontWeight: 800,
						letterSpacing: 4,
						opacity: targetP,
					}}
				>
					SASARAN RM1 BILION
				</div>
			</div>

			<div style={{position: 'absolute', right: 120, top: 330}}>
				<Rise delay={130}>
					<div
						style={{
							backgroundColor: C.white,
							color: C.navy,
							padding: '24px 36px',
							borderRadius: 6,
							borderLeft: `10px solid ${C.red}`,
							boxShadow: '0 20px 60px rgba(0,0,0,0.35)',
						}}
					>
						<div style={{fontSize: 26, fontWeight: 700, letterSpacing: 4, color: C.blue}}>PENINGKATAN</div>
						<div style={{fontSize: 64, fontWeight: 900, lineHeight: 1.1}}>
							<span style={{color: C.red}}>▲</span> RM28.5 JUTA
						</div>
						<div style={{fontSize: 34, fontWeight: 700}}>+2.7% berbanding 2025</div>
					</div>
				</Rise>
			</div>
		</AbsoluteFill>
	);
};

/* ================================================================== */
/* PEMISAH TVET (4.5s)                                                  */
/* ================================================================== */

export const TvetDivider: React.FC = () => {
	const f = useCurrentFrame();
	const sweep = interpolate(f, [18, 46], [0, 100], {...CLAMP, easing: EASE_OUT});
	return (
		<AbsoluteFill style={{fontFamily: FONT, color: C.white}}>
			<ShotStack shots={[{src: 'clips/karn_entrance.mp4', dur: 140, kb: 'in', rate: 0.8}]} />
			<Grade mode="center" strength={1.05} />
			<Bug />
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
				<Reveal delay={6}>
					<div style={{fontSize: 48, fontWeight: 700, letterSpacing: 26, color: C.mist}}>PENCAPAIAN</div>
				</Reveal>
				<Reveal delay={12} dur={26}>
					<div
						style={{
							fontSize: 330,
							fontWeight: 900,
							lineHeight: 1,
							letterSpacing: 10,
							backgroundImage: `linear-gradient(90deg, ${C.red} ${sweep}%, ${C.white} ${sweep}%)`,
							WebkitBackgroundClip: 'text',
							backgroundClip: 'text',
							color: 'transparent',
						}}
					>
						TVET
					</div>
				</Reveal>
				<Reveal delay={24}>
					<div style={{fontSize: 56, fontWeight: 800, letterSpacing: 18}}>MCORP 2026</div>
				</Reveal>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

/* ================================================================== */
/* STATISTIK TVET (6s)                                                  */
/* ================================================================== */

export type TvetStatProps = {
	n: number;
	shot: Shot;
	to: number;
	decimals?: number;
	prefix?: string;
	suffix?: string;
	label: string;
	sub: string;
	extra?: {kind: 'bar'; pct: number; text: string} | {kind: 'dots'; lit: number; total: number};
};

const PctBar: React.FC<{pct: number; text: string; delay: number}> = ({pct, text, delay}) => {
	const f = useCurrentFrame();
	const p = interpolate(f, [delay, delay + 40], [0, pct / 100], {...CLAMP, easing: Easing.bezier(0.15, 0.85, 0.25, 1)});
	return (
		<Rise delay={delay - 4} dist={20}>
			<div style={{width: 900}}>
				<div style={{display: 'flex', justifyContent: 'space-between', fontSize: 30, fontWeight: 700, marginBottom: 12}}>
					<span style={{color: C.mist}}>{text}</span>
					<span>{Math.round(p * 100)}%</span>
				</div>
				<div style={{height: 16, backgroundColor: 'rgba(255,255,255,0.2)', borderRadius: 8}}>
					<div style={{height: 16, width: `${p * 100}%`, backgroundColor: C.red, borderRadius: 8}} />
				</div>
			</div>
		</Rise>
	);
};

const Dots: React.FC<{lit: number; total: number; delay: number}> = ({lit, total, delay}) => {
	const f = useCurrentFrame();
	return (
		<div style={{display: 'flex', gap: 12}}>
			{Array.from({length: total}).map((_, i) => {
				const d = delay + i * 1.6;
				const p = interpolate(f, [d, d + 8], [0, 1], {...CLAMP, easing: Easing.out(Easing.back(2))});
				const on = i < lit;
				return (
					<div
						key={i}
						style={{
							width: 22,
							height: 22,
							borderRadius: 11,
							scale: String(p),
							backgroundColor: on ? C.red : 'transparent',
							border: `3px solid ${on ? C.red : 'rgba(255,255,255,0.6)'}`,
						}}
					/>
				);
			})}
		</div>
	);
};

export const TvetStat: React.FC<TvetStatProps> = ({n, shot, to, decimals = 0, prefix, suffix, label, sub, extra}) => {
	const v = useCount(to, 14, 46);
	return (
		<AbsoluteFill style={{fontFamily: FONT, color: C.white}}>
			<ShotStack shots={[shot]} />
			<Grade mode="center" />
			<Bug />
			<div style={{position: 'absolute', left: 120, top: 96}}>
				<SectionTag index={`0${n}`} label="Pencapaian TVET MCORP 2026" />
			</div>
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center', paddingTop: 60}}>
				<Rise delay={8} dist={30}>
					<div style={{fontSize: 230, fontWeight: 900, lineHeight: 1, letterSpacing: -4, fontVariantNumeric: 'tabular-nums', textShadow: '0 10px 50px rgba(0,0,0,0.45)'}}>
						{prefix ? <span style={{fontSize: 120, marginRight: 12}}>{prefix}</span> : null}
						{fmt(v, decimals)}
						{suffix ? <span style={{fontSize: 110, marginLeft: 18, color: C.mist}}>{suffix}</span> : null}
					</div>
				</Rise>
				<Reveal delay={26} style={{marginTop: 18}}>
					<div style={{fontSize: 60, fontWeight: 800, textTransform: 'uppercase', letterSpacing: 2}}>{label}</div>
				</Reveal>
				<div style={{marginTop: 18}}>
					<RedBar delay={34} width={120} />
				</div>
				<Reveal delay={38} style={{marginTop: 20}}>
					<div style={{fontSize: 36, fontWeight: 600, color: C.mist, maxWidth: 1400}}>{sub}</div>
				</Reveal>
				<div style={{marginTop: 44}}>
					{extra?.kind === 'bar' ? <PctBar pct={extra.pct} text={extra.text} delay={52} /> : null}
					{extra?.kind === 'dots' ? <Dots lit={extra.lit} total={extra.total} delay={50} /> : null}
				</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

/* ================================================================== */
/* PENUTUP TVET (6s)                                                    */
/* ================================================================== */

export const Closing: React.FC = () => (
	<AbsoluteFill style={{fontFamily: FONT, color: C.white}}>
		<ShotStack
			shots={[
				{src: 'img/tvet_crew.jpg', dur: 95, kb: 'in'},
				{src: 'img/tvet_stage.jpg', dur: 100, kb: 'out'},
			]}
			fade={18}
		/>
		<Grade mode="center" />
		<Bug />
		<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center'}}>
			<Reveal delay={8}>
				<div style={{fontSize: 46, fontWeight: 700, letterSpacing: 18, color: C.mist}}>MCORP MEMPERKUKUH</div>
			</Reveal>
			<Reveal delay={16} dur={26}>
				<div style={{fontSize: 150, fontWeight: 900, lineHeight: 1.05}}>
					TVET <span style={{color: C.red}}>MELAKA</span>
				</div>
			</Reveal>
			<div style={{display: 'flex', gap: 22, marginTop: 50}}>
				<Pill text="Latihan Kemahiran" delay={40} />
				<Pill text="Kerjasama Industri" delay={48} />
				<Pill text="Akses Peluang Pekerjaan" delay={56} />
			</div>
		</AbsoluteFill>
	</AbsoluteFill>
);

/* ================================================================== */
/* KAD AKHIR (5s)                                                       */
/* ================================================================== */

export const EndCard: React.FC = () => {
	const f = useCurrentFrame();
	const logoP = interpolate(f, [6, 34], [0, 1], {...CLAMP, easing: EASE_OUT});
	const out = interpolate(f, [130, 150], [0, 1], CLAMP);
	return (
		<AbsoluteFill style={{backgroundColor: C.white, fontFamily: FONT, color: C.navy}}>
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
				<div
					style={{
						width: 640,
						opacity: logoP,
						scale: String(interpolate(logoP, [0, 1], [0.9, 1])),
						clipPath: `inset(0 ${(1 - logoP) * 100}% 0 0)`,
					}}
				>
					<Img src={staticFile('img/logo.png')} style={{width: '100%'}} />
				</div>
				<Reveal delay={36} style={{marginTop: 56}}>
					<div style={{fontSize: 40, fontWeight: 800, letterSpacing: 16, color: C.blue}}>
						PENCAPAIAN UTAMA <span style={{color: C.red}}>2026</span>
					</div>
				</Reveal>
			</AbsoluteFill>
			<div style={{position: 'absolute', left: 0, bottom: 0, height: 14, width: `${interpolate(f, [20, 60], [0, 100], {...CLAMP, easing: EASE_OUT})}%`, backgroundColor: C.red}} />
			<AbsoluteFill style={{backgroundColor: '#000', opacity: out}} />
		</AbsoluteFill>
	);
};
