import {loadFont} from '@remotion/fonts';
import {Easing, staticFile} from 'remotion';

// Montserrat (variable 400–900) disimpan dalam public/fonts
export const FONT = 'Montserrat';
loadFont({family: FONT, url: staticFile('fonts/Montserrat-latin.woff2'), weight: '400 900', format: 'woff2'});

// Palette diambil daripada logo MCORP
export const C = {
	navy: '#0A1238',
	navy2: '#141C52',
	blue: '#2B3080',
	red: '#ED1C24',
	white: '#FFFFFF',
	mist: '#C9D1E6',
};

export const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const EASE_IN_OUT = Easing.bezier(0.65, 0, 0.35, 1);
export const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const FPS = 30;
