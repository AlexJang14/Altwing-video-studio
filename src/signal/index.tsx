import React from 'react';
import {registerRoot,Composition} from 'remotion';
import {SignalModelViews} from './ModelViews';
import {SignalFilm} from './Film';
import {WingPromo} from './Promo';
const Root=()=> <><Composition id="Wangdoo-Signal-Model-Views" component={SignalModelViews} durationInFrames={360} fps={30} width={1080} height={1350}/><Composition id="The-Wing-Trap-Episode1" component={SignalFilm} durationInFrames={1860} fps={30} width={1080} height={1920}/><Composition id="AltWing-Find-Your-Wing-Promo" component={WingPromo} durationInFrames={450} fps={30} width={1080} height={1920}/></>;
registerRoot(Root);
