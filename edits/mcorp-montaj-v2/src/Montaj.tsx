import React from 'react';
import {Audio} from '@remotion/media';
import {AbsoluteFill, staticFile} from 'remotion';
import {linearTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {Swipe} from './components';
import {ProjectProps, ProjectScene} from './scenes/ProjectScene';
import {AssetScene, Closing, EndCard, Hook, TitleCard, TvetDivider, TvetStat, TvetStatProps} from './scenes/Special';

/* ------------------------------------------------------------------ */
/* Kandungan projek (teks daripada draf Pencapaian MCORP 2026)          */
/* ------------------------------------------------------------------ */

export const PROJECTS: (ProjectProps & {id: string; dur: number})[] = [
	{
		id: 'FAIX',
		dur: 435,
		index: '01',
		category: 'Projek Pembangunan',
		title: ['Fakulti Kecerdasan Buatan', '& Keselamatan Siber'],
		titleSize: 80,
		subtitle: 'FAIX  •  Kerjasama strategik MCORP × UTeM',
		shots: [
			{src: 'clips/faix_arch.mp4', dur: 76, kb: 'in'},
			{src: 'clips/faix_stairs.mp4', dur: 105, kb: 'left'},
			{src: 'clips/faix_hall.mp4', dur: 105, kb: 'in'},
			{src: 'img/faix_group.jpg', dur: 150, kb: 'out'},
		],
		stats: [
			{kind: 'ring', pct: 85, label: 'Kemajuan projek'},
			{kind: 'num', to: 450000, prefix: 'RM', label: 'Sewaan sebulan, selama 9 tahun'},
			{kind: 'num', to: 48.6, decimals: 1, prefix: 'RM', suffix: 'JUTA', label: 'Potensi hasil sewaan'},
		],
		facts: [
			{k: 'Jangka siap', v: '13 Februari 2027', date: {d: 13, m: 2, y: 2027}},
			{k: 'Aspirasi', v: 'Melaka hab AI & keselamatan siber'},
		],
	},
	{
		id: 'MIP',
		dur: 375,
		index: '02',
		category: 'Projek Pembangunan',
		title: ['Melaka', 'Inland Port'],
		titleSize: 110,
		subtitle: 'Pintu masuk logistik strategik Melaka',
		shots: [
			{src: 'clips/mip_gate.mp4', dur: 110, kb: 'in'},
			{src: 'clips/mip_train.mp4', dur: 100, kb: 'left'},
			{src: 'clips/mip_aerial.mp4', dur: 90, kb: 'in'},
			{src: 'img/mip_pecah.jpg', dur: 90, kb: 'out'},
		],
		stats: [
			{kind: 'num', to: 12600, suffix: 'TEU', label: 'Kapasiti pengendalian sebulan'},
			{kind: 'num', to: 50.4, decimals: 1, prefix: 'RM', suffix: 'JUTA', label: 'Anggaran hasil setahun'},
			{kind: 'num', to: 500, suffix: '+', label: 'Peluang pekerjaan'},
		],
		facts: [
			{k: 'Kebenaran Merancang', v: 'Diluluskan Oktober 2026', date: {m: 10, y: 2026}},
			{k: 'Fasa pertama', v: 'Jangka siap November 2027', date: {m: 11, y: 2027}},
		],
	},
	{
		id: 'MHH',
		dur: 330,
		index: '03',
		category: 'Projek Pembangunan',
		title: ['Melaka', 'Halal Hub 2.0'],
		titleSize: 110,
		shots: [
			{src: 'img/mhh_pecah.jpg', dur: 120, kb: 'in'},
			{src: 'img/mhh_sign.jpg', dur: 120, kb: 'right'},
			{src: 'img/mhh_pecah2.jpg', dur: 110, kb: 'out'},
		],
		timeline: [
			{k: '17 April 2026', v: 'Majlis Pecah Tanah', date: {d: 17, m: 4, y: 2026}},
			{k: '30 Oktober 2026', v: 'Perjanjian jual beli PDG Properties × Kewpie', date: {d: 30, m: 10, y: 2026}},
		],
		stats: [{kind: 'num', to: 6, suffix: 'EKAR', label: 'Tanah dijual kepada Kewpie Malaysia'}],
	},
	{
		id: 'GTP',
		dur: 300,
		index: '04',
		category: 'Projek Pembangunan',
		title: ['German', 'Technology Park'],
		titleSize: 110,
		subtitle: 'GTP',
		shots: [
			{src: 'img/gtp_ribbon.jpg', dur: 110, kb: 'in'},
			{src: 'img/gtp_open.jpg', dur: 100, kb: 'left'},
			{src: 'img/gtp_invest.jpg', dur: 110, kb: 'out'},
		],
		timeline: [{k: '6 Februari 2026', v: 'Perasmian Galeri Jualan GTP', date: {d: 6, m: 2, y: 2026}}],
		statsHeading: 'Rundingan bersama pelabur berpotensi',
		stats: [
			{kind: 'text', value: 'Sesotech', label: 'Pelabur berpotensi'},
			{kind: 'text', value: 'BROLL – Buntpigmente', label: 'GmbH & Co. KG'},
		],
	},
	{
		id: 'Maya',
		dur: 270,
		index: '05',
		category: 'Projek Pembangunan',
		title: ['Maya Resort,', 'Umbai'],
		titleSize: 110,
		subtitle: 'Produk pelancongan baharu Melaka',
		shots: [
			{src: 'clips/maya_aerial.mp4', dur: 90, kb: 'in'},
			{src: 'clips/maya_entrance.mp4', dur: 48, trim: 10, kb: 'in'},
			{src: 'clips/maya_aerial2.mp4', dur: 58, kb: 'left'},
			{src: 'img/maya_dig.jpg', dur: 80, kb: 'out'},
		],
		facts: [
			{k: 'Kebenaran Merancang', v: 'Diluluskan Jun 2026', date: {m: 6, y: 2026}},
			{k: 'Jangka siap', v: 'November 2027', date: {m: 11, y: 2027}},
		],
		tags: ['Pelancongan', 'Hospitaliti & Perkhidmatan', 'Usahawan Tempatan'],
	},
	{
		id: 'Geopark',
		dur: 300,
		index: '06',
		category: 'Projek Pembangunan',
		title: ['Pusat Informasi Taman Laut', '& Galeri Geopark Melaka'],
		titleSize: 76,
		subtitle: 'Pulau Besar, Melaka',
		shots: [
			{src: 'clips/geo_aerial.mp4', dur: 40, kb: 'in'},
			{src: 'clips/geo_boat.mp4', dur: 80, kb: 'in'},
			{src: 'img/geo_model.jpg', dur: 85, kb: 'out'},
			{src: 'clips/geo_aquarium.mp4', dur: 52, kb: 'in'},
			{src: 'img/geo_tour.jpg', dur: 82, kb: 'out'},
		],
		stats: [
			{kind: 'text', value: 'Geopark Kebangsaan', label: 'Menyokong salah satu kriteria penarafan'},
		],
	},
];

export const TVET: (TvetStatProps & {dur: number})[] = [
	{
		n: 1,
		dur: 180,
		shot: {src: 'img/tvet_scaffold.jpg', dur: 200, kb: 'in'},
		to: 9.4,
		decimals: 1,
		prefix: 'RM',
		suffix: 'JUTA',
		label: 'Dana TVET Negeri Melaka',
		sub: 'Telah dimanfaatkan bagi pembangunan TVET negeri',
		extra: {kind: 'bar', pct: 94, text: 'Penggunaan peruntukan'},
	},
	{
		n: 2,
		dur: 180,
		shot: {src: 'clips/karn_crowd.mp4', dur: 200, kb: 'in', rate: 0.7},
		to: 13471,
		label: 'Pengunjung berdaftar',
		sub: 'Karnival TVET Negeri Melaka & Mesra MYFutureJobs 2026',
	},
	{
		n: 3,
		dur: 180,
		shot: {src: 'img/tvet_booth.jpg', dur: 200, kb: 'out'},
		to: 2232,
		label: 'Kekosongan jawatan',
		sub: 'Ditawarkan oleh 32 majikan  •  914 kekosongan di Melaka',
	},
	{
		n: 4,
		dur: 180,
		shot: {src: 'clips/retort_group.mp4', dur: 200, kb: 'in', rate: 0.75},
		to: 27,
		suffix: '/ 29',
		label: 'Permohonan diluluskan',
		sub: 'Dana Inisiatif TVET Melaka: kemahiran, inovasi & khidmat komuniti',
		extra: {kind: 'dots', lit: 27, total: 29},
	},
	{
		n: 5,
		dur: 200,
		shot: {src: 'img/tvet_tech.jpg', dur: 200, kb: 'in'},
		to: 7148,
		label: 'Pelajar daripada 62 institusi',
		sub: 'Ambilan sehingga September 2026  •  Data Raya TVET Negeri Melaka',
	},
];

/* ------------------------------------------------------------------ */
/* Garis masa                                                           */
/* ------------------------------------------------------------------ */

const SWIPE = 24;
const FADE = 14;
export const HOOK_DUR = 180;
export const TITLE_DUR = 120;
export const ASSET_DUR = 270;
export const DIVIDER_DUR = 135;
export const CLOSING_DUR = 160;
export const END_DUR = 150;

// Overlay tidak memendekkan garis masa; transisi fade memendekkan.
export const TOTAL_DUR =
	HOOK_DUR +
	TITLE_DUR +
	ASSET_DUR +
	PROJECTS.reduce((a, p) => a + p.dur, 0) +
	DIVIDER_DUR +
	TVET.reduce((a, t) => a + t.dur, 0) -
	(TVET.length - 1) * FADE +
	CLOSING_DUR -
	FADE +
	END_DUR -
	FADE;

const swipe = (key: string) => (
	<TransitionSeries.Overlay key={key} durationInFrames={SWIPE}>
		<Swipe />
	</TransitionSeries.Overlay>
);

export const Montaj: React.FC = () => {
	const items: React.ReactNode[] = [];
	items.push(
		<TransitionSeries.Sequence key="hook" name="Hook" durationInFrames={HOOK_DUR}>
			<Hook />
		</TransitionSeries.Sequence>,
		swipe('s0'),
		<TransitionSeries.Sequence key="title" name="Tajuk" durationInFrames={TITLE_DUR}>
			<TitleCard />
		</TransitionSeries.Sequence>,
		swipe('s1'),
		<TransitionSeries.Sequence key="asset" name="Nilai Aset" durationInFrames={ASSET_DUR}>
			<AssetScene />
		</TransitionSeries.Sequence>,
	);
	PROJECTS.forEach((p) => {
		items.push(
			swipe(`sw-${p.id}`),
			<TransitionSeries.Sequence key={p.id} name={p.id} durationInFrames={p.dur}>
				<ProjectScene {...p} />
			</TransitionSeries.Sequence>,
		);
	});
	items.push(
		swipe('s-tvet'),
		<TransitionSeries.Sequence key="div" name="TVET" durationInFrames={DIVIDER_DUR}>
			<TvetDivider />
		</TransitionSeries.Sequence>,
	);
	TVET.forEach((t, i) => {
		if (i === 0) items.push(swipe('s-t0'));
		else
			items.push(
				<TransitionSeries.Transition key={`f${i}`} presentation={fade()} timing={linearTiming({durationInFrames: FADE})} />,
			);
		items.push(
			<TransitionSeries.Sequence key={`t${i}`} name={`TVET ${t.n}`} durationInFrames={t.dur}>
				<TvetStat {...t} />
			</TransitionSeries.Sequence>,
		);
	});
	items.push(
		<TransitionSeries.Transition key="fc" presentation={fade()} timing={linearTiming({durationInFrames: FADE})} />,
		<TransitionSeries.Sequence key="close" name="Penutup" durationInFrames={CLOSING_DUR}>
			<Closing />
		</TransitionSeries.Sequence>,
		<TransitionSeries.Transition key="fe" presentation={fade()} timing={linearTiming({durationInFrames: FADE})} />,
		<TransitionSeries.Sequence key="end" name="Kad Akhir" durationInFrames={END_DUR}>
			<EndCard />
		</TransitionSeries.Sequence>,
	);
	return (
		<AbsoluteFill>
			<TransitionSeries>{items}</TransitionSeries>
			{/* Lagu (diedit ikut panjang video) + VO, dicampur & di-duck */}
			<Audio src={staticFile('audio/mix.wav')} />
		</AbsoluteFill>
	);
};
