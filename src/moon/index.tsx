import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {MoonModelViews} from './ModelViews';
import {MoonFilm} from './Film';
const Root = () => <><Composition id="Wangdoo-Moon-Model-Views" component={MoonModelViews} durationInFrames={420} fps={30} width={1080} height={1350}/><Composition id="The-Moon-Opened-Episode1" component={MoonFilm} durationInFrames={2220} fps={30} width={1080} height={1920}/></>;
registerRoot(Root);
