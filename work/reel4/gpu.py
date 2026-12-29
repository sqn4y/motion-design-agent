import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import moderngl as gl,skia as sk
glctx=gl.create_standalone_context(require=330)
print(glctx.info['GL_RENDERER'],flush=True)
gpu=sk.GrDirectContext.MakeGL()
assert gpu is not None
gpu.setResourceCacheLimit(512*1024*1024)
surface=sk.Surface.MakeRenderTarget(gpu,sk.Budgeted.kNo,sk.ImageInfo.MakeN32Premul(1080,1920),4)
assert surface is not None
if __name__=='__main__':
    import make as m, time
    m.surface=surface
    t=time.time()
    for name in ['friends','feed','search','live']:
        for j in range(10):
            im=m.getarray(m.frame(m.by[name],j+32))
            if j==3:m.cv2.imwrite('test-'+name+'.jpg',m.cv2.resize(im,(315,560)))
        print(name,time.time()-t,flush=True)
        t=time.time()

def mattes(code):
    vertex="""#version 330
    void main() {
      vec2 p=vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
      gl_Position=vec4(p*2.-1.,0.,1.);
    }"""
    frag="#version 330\nout vec4 color;\n"+code.replace('half4 main(float2 p)','half4 calc(float2 p)').replace('shader ','sampler2D ').replace('half4','vec4').replace('float2','vec2').replace('float3','vec3').replace('float4','vec4').replace('src.eval(uv).rgb','texture(src,uv/vec2(1080.,1920.)).bgr').replace('msk.eval(uv*.5).r','texture(msk,uv/vec2(1080.,1920.)).r')
    frag=frag.replace('luma.xxx','vec3(luma)')
    frag+="\nvoid main(){color=calc(gl_FragCoord.xy);}"
    ctx=glctx
    prog=ctx.program(vertex_shader=vertex,fragment_shader=frag)
    vao=ctx.vertex_array(prog,[])
    tex=ctx.texture((1080,1920),4)
    msk=ctx.texture((540,960),1)
    screen=ctx.texture((1080,1920),4)
    fbo=ctx.framebuffer(screen)
    for pic in (tex,msk):
        pic.repeat_x=False;pic.repeat_y=False
        pic.filter=(gl.LINEAR,gl.LINEAR)
    prog['msk']=1
    prog['src']=0
    glinfo=sk.GrGLTextureInfo(3553,screen.glo,32856)
    grtex=sk.GrBackendTexture(1080,1920,sk.GrMipmapped.kNo,glinfo)
    image=sk.Image.MakeFromTexture(gpu,grtex,sk.GrSurfaceOrigin.kTopLeft_GrSurfaceOrigin,sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    assert image is not None
    def render(img,m,ln,l,p):
        fbo.use()
        ctx.enable_only(0);ctx.scissor=None
        fbo.color_mask=(True,True,True,True)
        tex.write(img.data);msk.write(m.data)
        tex.use(0);msk.use(1)
        prog['lens']=ln;prog['lights']=l;prog['pal']=p
        vao.render(vertices=3)
        gpu.resetContext()
        return image
    return render

