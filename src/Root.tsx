import {CallFilm} from './call/Film';
import {MoonFilm} from './moon/Film';
import {MoonModelViews} from './moon/ModelViews';
import {CallModelViews} from './call/ModelViews';
import {DualityFilm} from './duality/Film';
import {DualityModelViews} from './duality/ModelViews';
import {LastLightFilm as HeroV2Film,ShieldPossibility as HeroShield,BoostPossibility as HeroBoost} from './heroV2/Film';
import {HeroModelViews} from './heroV2/ModelViews';
import{LastLightFilm,MedicalLive,ShieldPossibility,BoostPossibility}from'./lastLight/Film';
import{ExpressionGate as LastLightExpressions}from'./lastLight/ExpressionGate';
import{WingRevealFilm,BoostSimulation,ShieldSimulation}from'./wingReveal/Film';
import{ExpressionGate as WingExpressions}from'./wingReveal/ExpressionGate';
import {DockingFilm} from './docking/Film';
import {Security as DockingSecurity,SecurityFinale as DockingFinale,MissingPortrait as DockingPortrait} from './docking/Security';
import {ExpressionGate as DockingExpressions} from './docking/ExpressionGate';
import {DirectorsCutFilm} from './directorsCut/Film';
import {Security as DCSecurity,SecurityFinale as DCFinale,MissingPortrait as DCPortrait} from './directorsCut/Security';
import {ExpressionGate as DCExpressions} from './directorsCut/ExpressionGate';
import {IdentityAudit} from './directorsCut/IdentityAudit';
import{FakeSOSFilm}from'./fakeSOS/Film';
import{Security as FakeSOSSecurity,MissingPortrait as FakeSOSPortrait}from'./fakeSOS/Security';
import{ExpressionGate as FakeSOSExpressions}from'./fakeSOS/ExpressionGate';
import{ThreeKnocksFilm}from'./threeKnocks/Film';
import{Security,SecurityFinale,MissingPortrait,ScoutLook}from'./threeKnocks/Security';
import {EmptyRoomFilm}from './emptyRoom/Film';
import {RoomCharacterGate}from './emptyRoom/CharacterGate';
import {RoomShipLive}from './emptyRoom/ShipLive';
import React from 'react';
import {ResetFilm}from './reset/Film';
import {ResetCharacterGate}from './reset/CharacterGate';
import {ResetShipLive}from './reset/ShipLive';
import {Composition} from 'remotion';
import {Episode,CharacterPreview} from './Episode';
import {EPISODE} from './config';
import {WangdooLookdev} from './episode2/WangdooLookdev';
import {Episode2} from './episode2/Episode2';
import {EPISODE2} from './episode2/config';
import {CinematicEpisode1,CinematicEpisode2} from './cinematic/Film';
import {PlushLookdev} from './rescue/Lookdev';
import {RescueEpisode1,RescueEpisode2,RescueEpisode3} from './rescue/Film';
import {PlushMemory,TrainingMemory,SecurityFeed,WarningFeed} from './rescue/Assets';
export const RemotionRoot:React.FC=()=><>
  <Composition id="The-Moon-Opened-Episode1" component={MoonFilm} durationInFrames={2220} fps={30} width={1080} height={1920}/>
  <Composition id="Wangdoo-Moon-Model-Views" component={MoonModelViews} durationInFrames={420} fps={30} width={1080} height={1350}/>
  <Composition id="Who-Called-Wangdoo-Episode1" component={CallFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Wangdoo-Coherent-Model-Views" component={CallModelViews} durationInFrames={480} fps={30} width={1080} height={1350}/>
  <Composition id="It-Knows-Wangdoo-Episode1" component={DualityFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Wangdoo-Duality-Model-Views" component={DualityModelViews} durationInFrames={480} fps={30} width={1080} height={1350}/>
  <Composition id="Hero-V2-Episode1" component={HeroV2Film} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Hero-V2-Shield" component={HeroShield} durationInFrames={72} fps={30} width={1080} height={900}/>
  <Composition id="Hero-V2-Boost" component={HeroBoost} durationInFrames={72} fps={30} width={1080} height={900}/>
  <Composition id="Hero-V2-Model-Views" component={HeroModelViews} durationInFrames={360} fps={30} width={1080} height={1350}/>
  <Composition id="Last-Light-Episode1" component={LastLightFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Last-Light-Medical-Live" component={MedicalLive} durationInFrames={210} fps={30} width={960} height={720}/>
  <Composition id="Last-Light-Shield-Possibility" component={ShieldPossibility} durationInFrames={72} fps={30} width={1080} height={900}/>
  <Composition id="Last-Light-Boost-Possibility" component={BoostPossibility} durationInFrames={72} fps={30} width={1080} height={900}/>
  <Composition id="Last-Light-Expressions" component={LastLightExpressions} durationInFrames={270} fps={30} width={1080} height={1350}/>
  <Composition id="Wing-Reveal-Episode1" component={WingRevealFilm} durationInFrames={2040} fps={30} width={1080} height={1920}/>
  <Composition id="Wing-Reveal-Boost-Simulation" component={BoostSimulation} durationInFrames={90} fps={30} width={1080} height={1920}/>
  <Composition id="Wing-Reveal-Shield-Simulation" component={ShieldSimulation} durationInFrames={90} fps={30} width={1080} height={1920}/>
  <Composition id="Wing-Reveal-Expressions" component={WingExpressions} durationInFrames={270} fps={30} width={1080} height={1350}/>
  <Composition id="Docking-Rebuild-Episode1" component={DockingFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Docking-Rebuild-Security-Entry" component={DockingSecurity} durationInFrames={270} fps={30} width={960} height={720}/>
  <Composition id="Docking-Rebuild-Security-Finale" component={DockingFinale} durationInFrames={48} fps={30} width={960} height={720}/>
  <Composition id="Docking-Rebuild-Portrait" component={DockingPortrait} durationInFrames={30} fps={30} width={960} height={1080}/>
  <Composition id="Docking-Rebuild-Expressions" component={DockingExpressions} durationInFrames={180} fps={30} width={1080} height={1350}/>
  <Composition id="Directors-Cut-Episode1" component={DirectorsCutFilm} durationInFrames={2160} fps={30} width={1080} height={1920}/>
  <Composition id="Directors-Cut-Security-Entry" component={DCSecurity} durationInFrames={330} fps={30} width={960} height={720}/>
  <Composition id="Directors-Cut-Security-Finale" component={DCFinale} durationInFrames={48} fps={30} width={960} height={720}/>
  <Composition id="Directors-Cut-Portrait" component={DCPortrait} durationInFrames={30} fps={30} width={960} height={1080}/>
  <Composition id="Directors-Cut-Expressions" component={DCExpressions} durationInFrames={180} fps={30} width={1080} height={1350}/>
  <Composition id="Directors-Cut-Identity-Audit" component={IdentityAudit} durationInFrames={120} fps={30} width={1080} height={1920}/>
  <Composition id="Fake-SOS-Episode1" component={FakeSOSFilm} durationInFrames={2160} fps={30} width={1080} height={1920}/>
  <Composition id="Fake-SOS-Security" component={FakeSOSSecurity} durationInFrames={270} fps={30} width={960} height={720}/>
  <Composition id="Fake-SOS-Portrait" component={FakeSOSPortrait} durationInFrames={30} fps={30} width={960} height={1080}/>
  <Composition id="Fake-SOS-Expressions" component={FakeSOSExpressions} durationInFrames={180} fps={30} width={1080} height={1350}/>
  <Composition id="Three-Knocks-Episode1" component={ThreeKnocksFilm} durationInFrames={2160} fps={30} width={1080} height={1920}/>
  <Composition id="Three-Knocks-Security-Entry" component={Security} durationInFrames={300} fps={30} width={960} height={720}/>
  <Composition id="Three-Knocks-Security-Finale" component={SecurityFinale} durationInFrames={120} fps={30} width={960} height={720}/>
  <Composition id="Three-Knocks-Missing-Portrait" component={MissingPortrait} durationInFrames={30} fps={30} width={960} height={1080}/>
  <Composition id="Three-Knocks-Scout-Look" component={ScoutLook} durationInFrames={30} fps={30} width={1080} height={1350}/>

  <Composition id="Empty-Room-Episode1" component={EmptyRoomFilm} durationInFrames={2040} fps={30} width={1080} height={1920}/>
  <Composition id="Empty-Room-Characters" component={RoomCharacterGate} durationInFrames={120} fps={30} width={1080} height={1350}/>
  <Composition id="Empty-Room-Ship-Live" component={RoomShipLive} durationInFrames={300} fps={30} width={960} height={720}/>
  <Composition id="Reset-Episode1" component={ResetFilm} durationInFrames={2100} fps={30} width={1080} height={1920}/>
  <Composition id="Reset-Opening" component={ResetFilm} durationInFrames={450} fps={30} width={1080} height={1920}/>
  <Composition id="Reset-Character-Gate" component={ResetCharacterGate} durationInFrames={120} fps={30} width={1080} height={1350}/>
  <Composition id="Reset-Ship-Live" component={ResetShipLive} durationInFrames={180} fps={30} width={960} height={720}/>
  <Composition id="Rescue-Episode1" component={RescueEpisode1} durationInFrames={2160} fps={30} width={1080} height={1920}/>
  <Composition id="Rescue-Episode2" component={RescueEpisode2} durationInFrames={2160} fps={30} width={1080} height={1920}/>
  <Composition id="Rescue-Episode3" component={RescueEpisode3} durationInFrames={2190} fps={30} width={1080} height={1920}/>
  <Composition id="Rescue-Memory-Plush" component={PlushMemory} durationInFrames={30} fps={30} width={960} height={720}/>
  <Composition id="Rescue-Memory-Training" component={TrainingMemory} durationInFrames={30} fps={30} width={960} height={720}/>
  <Composition id="Rescue-Security-Feed" component={SecurityFeed} durationInFrames={60} fps={15} width={720} height={720}/>
  <Composition id="Rescue-Warning-Feed" component={WarningFeed} durationInFrames={60} fps={15} width={720} height={720}/>
  <Composition id="Wangdoo-Plush-Master" component={PlushLookdev} durationInFrames={90} fps={30} width={1080} height={1350}/>
  <Composition id="Cinematic-Episode1" component={CinematicEpisode1} durationInFrames={1740} fps={30} width={1080} height={1920}/>
  <Composition id="Cinematic-Episode2" component={CinematicEpisode2} durationInFrames={1770} fps={30} width={1080} height={1920}/>
  <Composition id="TheLastWing-Episode2" component={Episode2} durationInFrames={EPISODE2.durationInFrames} fps={EPISODE2.fps} width={EPISODE2.width} height={EPISODE2.height}/>
  <Composition id="Wangdoo-Episode2" component={WangdooLookdev} durationInFrames={120} fps={30} width={1080} height={1350}/>
  <Composition id="TheLastWing-Episode1" component={Episode} durationInFrames={EPISODE.durationInFrames} fps={EPISODE.fps} width={EPISODE.width} height={EPISODE.height}/>
  <Composition id="CharacterPreview" component={CharacterPreview} durationInFrames={120} fps={30} width={1080} height={1350}/>
</>;
