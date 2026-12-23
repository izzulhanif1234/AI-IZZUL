import React from 'react';
import {AbsoluteFill} from 'remotion';
import {
	Bug,
	Fact,
	FactChip,
	Grade,
	Pill,
	Reveal,
	RedBar,
	SectionTag,
	Shot,
	ShotStack,
	Stat,
	StatCard,
	Timeline,
} from '../components';
import {C, FONT} from '../theme';

export type ProjectProps = {
	index: string;
	category: string;
	title: string[];
	titleSize?: number;
	subtitle?: string;
	shots: Shot[];
	stats?: Stat[];
	statsHeading?: string;
	facts?: Fact[];
	timeline?: Fact[];
	tags?: string[];
};

/** Templat babak projek: media penuh, teks di kiri, data di bawah. */
export const ProjectScene: React.FC<ProjectProps> = ({
	index,
	category,
	title,
	titleSize = 96,
	subtitle,
	shots,
	stats = [],
	statsHeading,
	facts = [],
	timeline = [],
	tags = [],
}) => {
	const titleEnd = 16 + title.length * 6;
	const subAt = titleEnd + 10;
	const dataAt = subAt + 22;
	const factAt = dataAt + stats.length * 14 + (statsHeading ? 8 : 0) + 8;
	const tagAt = factAt + facts.length * 10 + 6;

	return (
		<AbsoluteFill style={{fontFamily: FONT, color: C.white}}>
			<ShotStack shots={shots} />
			<Grade mode="left" />
			<Bug />

			<div style={{position: 'absolute', left: 120, top: 96, right: 120}}>
				<SectionTag index={index} label={category} />
				<div style={{marginTop: 34}}>
					{title.map((line, i) => (
						<Reveal key={i} delay={16 + i * 6}>
							<div
								style={{
									fontSize: titleSize,
									fontWeight: 900,
									lineHeight: 1.02,
									letterSpacing: -1,
									textTransform: 'uppercase',
									textShadow: '0 6px 30px rgba(0,0,0,0.35)',
								}}
							>
								{line}
							</div>
						</Reveal>
					))}
				</div>
				<div style={{marginTop: 22}}>
					<RedBar delay={titleEnd} width={160} />
				</div>
				{subtitle ? (
					<Reveal delay={subAt} style={{marginTop: 22}}>
						<div style={{fontSize: 40, fontWeight: 600, color: C.mist}}>{subtitle}</div>
					</Reveal>
				) : null}
			</div>

			<div
				style={{
					position: 'absolute',
					left: 120,
					right: 120,
					bottom: 96,
					display: 'flex',
					flexDirection: 'column',
					gap: 34,
				}}
			>
				{timeline.length ? <Timeline items={timeline} delay={dataAt} /> : null}
				{statsHeading ? (
					<Reveal delay={dataAt}>
						<div style={{fontSize: 26, fontWeight: 700, letterSpacing: 6, color: C.mist}}>
							{statsHeading.toUpperCase()}
						</div>
					</Reveal>
				) : null}
				{stats.length ? (
					<div style={{display: 'flex', gap: 26, alignItems: 'stretch'}}>
						{stats.map((s, i) => (
							<StatCard key={i} s={s} delay={dataAt + (statsHeading ? 8 : 0) + i * 14} />
						))}
					</div>
				) : null}
				{facts.length ? (
					<div style={{display: 'flex', gap: 70}}>
						{facts.map((fc, i) => (
							<FactChip key={i} fact={fc} delay={factAt + i * 14} />
						))}
					</div>
				) : null}
				{tags.length ? (
					<div style={{display: 'flex', gap: 18}}>
						{tags.map((t, i) => (
							<Pill key={i} text={t} delay={tagAt + i * 8} />
						))}
					</div>
				) : null}
			</div>
		</AbsoluteFill>
	);
};
