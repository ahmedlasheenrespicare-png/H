import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Img, Audio, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';
import './style.css';
const fade=(f,start,end)=>interpolate(f,[start,start+25,end-25,end],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
const rise=(f,start)=>interpolate(f,[start,start+40],[35,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.out(Easing.cubic)});
const Scene=({start,end,children})=>{const f=useCurrentFrame(); return <AbsoluteFill style={{opacity:fade(f,start,end)}}>{children}</AbsoluteFill>};
const Ring=({size,delay=0})=>{const f=useCurrentFrame();let s=1+((f+delay)%180)/240;return <div style={{position:'absolute',width:size,height:size,border:'1px solid rgba(201,230,216,.27)',borderRadius:'50%',left:'50%',top:'50%',transform:`translate(-50%,-50%) scale(${s})`,opacity:.65-((f+delay)%180)/400}}/>};
const Title=({eyebrow,main,sub,start})=>{const f=useCurrentFrame();return <div className="copy" style={{transform:`translateY(${rise(f,start)}px)`}}><div className="eyebrow">{eyebrow}</div><h1 dir="rtl">{main}</h1><div className="line"/><p dir="rtl">{sub}</p></div>};
const Photo=({src,position='center',start})=>{const f=useCurrentFrame();return <div className="photo"><Img src={staticFile(src)} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:position,transform:`scale(${1.03+Math.max(0,f-start)*.00023})`}}/><div className="photoShade"/></div>};
const Film=()=>{const f=useCurrentFrame();return <AbsoluteFill className="film">
<div className="grain"/><Ring size={700}/><Ring size={900} delay={60}/><Ring size={1100} delay={120}/>
<Scene start={0} end={200}><div className="productGlow"/><Img className="product" src={staticFile('reel_hearing_cutout.png')} style={{transform:`translateY(${Math.sin(f/45)*9}px) scale(${1+f*.00025})`}}/><Title eyebrow="SELA TONE  /  HEARING SOLUTIONS" main="التفاصيل تصنع الفرق" sub="رحلة تبدأ بالاستماع" start={0}/><div className="index">01 / 04</div></Scene>
<Scene start={180} end={390}><Photo src="story_care.png" position="center 68%" start={180}/><Title eyebrow="CARE  /  الرعاية" main="رعاية أقرب إليك" sub="كل رحلة سمع لها حكاية" start={180}/><div className="index">02 / 04</div></Scene>
<Scene start={370} end={580}><Photo src="story_connection.png" position="center 65%" start={370}/><Title eyebrow="CONNECTION  /  التواصل" main="لحظات تستحق أن تُسمع" sub="لأن التواصل يبدأ بصوت" start={370}/><div className="index">03 / 04</div></Scene>
<Scene start={560} end={760}><Photo src="story_laughter.png" position="center 65%" start={560}/><Title eyebrow="LIFE  /  الحياة" main="قريب من كل لحظة" sub="مع سيلا تون" start={560}/><div className="index">04 / 04</div></Scene>
<Scene start={740} end={925}><div className="endGlow"/><div className="endcard"><Img src={staticFile('logo_clean_transparent.png')} className="logo"/><div className="endline"/><div dir="rtl" className="cta">احجز فحصك الآن</div><div className="phone">+20 10 04960009</div><div dir="rtl" className="branches">القاهرة  ·  الإسماعيلية  ·  السويس  ·  العريش  ·  الشرقية</div></div></Scene>
<Audio src={staticFile('universfield-inspiring-technology-143015.mp3')} volume={frame=>frame<30?frame/30*.38:frame>870?Math.max(0,(900-frame)/30)*.38:.38}/>
</AbsoluteFill>};
const Root=()=> <Composition id="SelaToneFilm" component={Film} durationInFrames={900} fps={60} width={1920} height={1080}/>;
registerRoot(Root);
