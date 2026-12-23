import React from 'react';
import {Composition, Folder} from 'remotion';
import {Montaj, TOTAL_DUR, HOOK_DUR, ASSET_DUR, PROJECTS} from './Montaj';
import {Hook, AssetScene} from './scenes/Special';
import {ProjectScene} from './scenes/ProjectScene';
import {FPS} from './theme';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="Montaj" component={Montaj} durationInFrames={TOTAL_DUR} fps={FPS} width={1920} height={1080} />
		<Folder name="Babak">
			<Composition id="Hook" component={Hook} durationInFrames={HOOK_DUR} fps={FPS} width={1920} height={1080} />
			<Composition id="NilaiAset" component={AssetScene} durationInFrames={ASSET_DUR} fps={FPS} width={1920} height={1080} />
			{PROJECTS.map((p) => (
				<Composition key={p.id} id={p.id} component={ProjectScene} defaultProps={p} durationInFrames={p.dur} fps={FPS} width={1920} height={1080} />
			))}
		</Folder>
	</>
);
