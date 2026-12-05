import React from 'react';
import {registerRoot,Composition} from 'remotion';
import {SignalModelViews} from './ModelViews';
import {SignalFilm} from './Film';
const Root=()=> <><Composition id="Wangdoo-Signal-Model-Views" component={SignalModelViews} durationInFrames={210} fps={30} width={1080} height={1350}/><Composition id="The-Signal-Episode1" component={SignalFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/></>;
registerRoot(Root);
