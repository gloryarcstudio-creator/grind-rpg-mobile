"""Шрифты игры из Alegreya Sans и Alegreya Sans SC (открытая лицензия OFL): цифры ровные, буквы крупнее на одинаковом кегле, строка той же высоты, что была у Rubik.
letters.py ОТКУДА КУДА: берёт AlegreyaSans-ExtraBold.ttf и AlegreyaSansSC-Black.ttf, пишет EmberText.ttf и EmberCaps.ttf. Нужен fonttools"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset
src,out=sys.argv[1:3]
def make(file,name,big,wide):
    f=TTFont(src+'/'+file);cm=f.getBestCmap();G=set(f.getGlyphOrder())
    for t in f['cmap'].tables:
        for c in list(t.cmap):
            for tail in('.lf','.case') if chr(c) in '0123456789' else ('.lf',):
                if t.cmap[c]+tail in G: t.cmap[c]=t.cmap[c]+tail;break
    o=subset.Options();o.layout_features=['kern','mark','ccmp'];o.hinting=False;o.name_IDs=['*'];o.notdef_outline=True;s=subset.Subsetter(o)
    s.populate(unicodes=list(range(0x20,0x7F))+list(range(0xA0,0x180))+list(range(0x400,0x460))+[0x490,0x491]+[ord(c) for c in '–—‘’“”„•…‹›«»×→←↑↓₴€№−′″'])
    s.subset(f)
    for g,(w,l) in f['hmtx'].metrics.items():
        if w: f['hmtx'].metrics[g]=(w+wide,l+wide//2)
    # сдвиг рисунка на половину прибавки
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    if 'glyf' in f:
        gs=f.getGlyphSet();new={}
        for g in f.getGlyphOrder():
            p=TTGlyphPen(None);from fontTools.pens.recordingPen import DecomposingRecordingPen
            r=DecomposingRecordingPen(gs);gs[g].draw(r);r.replay(TransformPen(p,(1,0,0,1,wide//2 if f['hmtx'].metrics[g][0] else 0,0)));new[g]=p.glyph()
        for g,q in new.items(): f['glyf'][g]=q
        for g in f.getGlyphOrder(): f['hmtx'].metrics[g]=(f['hmtx'].metrics[g][0],getattr(f['glyf'][g],'xMin',0) or 0)
    u=f['head'].unitsPerEm=round(1000/big);a,d=round(u*.935),round(u*.25);f['hhea'].ascent=a;f['hhea'].descent=-d;f['hhea'].lineGap=0;q=f['OS/2'];q.sTypoAscender=a;q.sTypoDescender=-d;q.sTypoLineGap=0;q.usWinAscent=a;q.usWinDescent=d
    for c in(0x20,0xA0): f['hmtx'].metrics[f.getBestCmap()[c]]=(round(u*.26),0)  # родной пробел узок, и слова слипаются
    for r in f['name'].names:
        if r.nameID in(1,16): r.string=name
        elif r.nameID in(4,6): r.string=name
        elif r.nameID in(2,17): r.string='Regular'
        elif r.nameID==3: r.string=name+' 1'
    f['OS/2'].usWeightClass=400;f['head'].macStyle=0;f['OS/2'].fsSelection=64
    f.save(out+'/'+name+'.ttf');print(name,len(f.getBestCmap()),'upm',u)
make('AlegreyaSans-ExtraBold.ttf','EmberText',1.15,10)
make('AlegreyaSansSC-Black.ttf','EmberCaps',1.13,10)
