"""Prepare a two-scene file that opens and renders with no external requirements."""
S.render.resolution_x=1440;S.render.resolution_y=2560
S.eevee.taa_render_samples=16
moviepath(S,'Starlit-card')
wall=S.copy()
wall.name='02   星幕巡游   /   满屏壁纸'
wall.camera=fullcam
wall.render.resolution_x=1080;wall.render.resolution_y=1920
wall.eevee.taa_render_samples=16
moviepath(wall,'Starlit-wallpaper')
for c in [framecol,backcol]:
    wall.view_layers[0].layer_collection.children[c.name].exclude=True
if wall.compositing_node_group==S.compositing_node_group:
    wall.compositing_node_group=S.compositing_node_group.copy()
wall.compositing_node_group.name='壁纸   /   光晕'
for sc in (S,wall):
    for node in sc.compositing_node_group.nodes:
        if node.type=='R_LAYERS':node.scene=sc
    sc.frame_set(1)
    sc['插画编号']='152028950'
    sc['循环帧数']=240
    sc['贴图来源']='依据所附原画，由内置 ImageGen 生成。'
ctx.window.scene=S
ctx.view_layer.objects.active=hero
for obj in S.objects:obj.select_set(obj==hero)
ctx.view_layer.update()
guide=bpy.data.texts.new('00   星幕巡游   ·   阅读我')
guide.write('''星 幕 巡 游      /      S T A R L I T   P A R A D E

原画   152028950_p0.jpg       2268 × 4032 px
Blender 5.3.1   ·   EEVEE   ·   每秒 30 帧   ·   8 秒循环

01    观看
右上角「场景」从两套机位中选择。两个场景共用同一套浮雕、灯光和运动。
    01   立体绘卡     1440 × 2560    长焦摇臂，左右各 18 度，金边与星轨。
    02   满屏壁纸     1080 × 1920    正交相机，左右各 11.5 度，略裁边以覆盖整个画面。
在相机视图里按空格预览。若画面空白，按小键盘 0 回到相机。
第 1 到 240 帧用于输出。第 241 帧是第 1 帧对应的循环关键帧。
按 F12 渲染一帧，Ctrl + F12 输出 MP4 到工程旁的 renders 目录。
长焦镜头会影响观察角度，变换灯位和白模时建议用第 61 帧或第 181 帧对照。

02    浮雕与灯光
选中「01   星幕巡游   ·   插画浮雕」，在修改器面板调节深度和材质。
    浮雕高度      0.51     设为零可压平插画网格，卡牌前的独立物体仍会飞行。
    平滑次数       64      平滑高频深度。低频支撑与刚性保护写在 Relief guide 属性。
    受光比例      1.00     设为零对照不受灯光影响的原色。
    法线强度      0.92     控制头发、衣褶等细节的明暗方向。
    白模对照      0.00     设为 1 可看纯色浮雕，独立前景保留原色。
    粗糙度影响    1.00     设为零时统一为 0.51。
「00   总控」的自定义属性用于卡牌摆角、轮廓光、珠光反射与斜扫光。
需隐藏装饰时，可分别关闭「前景」「镀金画框」「烟火与星芒」集合。

03    运动细节
三只白鸽使用原画纹理，羽翼有抬翼和下拍两组形态键。鸟喙上的蓝丝由曲线连接。
四张扑克牌使用原画各自的 UV，独立旋转与升降。遮挡位置才显示补底图。
手杖和手部用连续高度约束。中央面部的深度和法线做了柔和处理。
烟花有八组错开的散射动画。六盏漫射与轮廓灯中含一盏聚光灯，另有两条反光灯。
地平金弧、银蓝星芒、飘落金箔和画框是独立几何物体。

04    贴图
原画及四张衍生图均已内嵌。源文件在 maps，生成时使用的英文提示词见 prompts.txt。
深度、法线、粗糙度图均按非彩色数据读取。近白远黑，正 Y 向上，深色更光滑。
辅助贴图根据单幅画面推断，适用于当前镜头范围。原画背面的结构没有重建。
''')
guide.cursor_set(0,character=0)
notes=bpy.data.texts.new('01   ImageGen   ·   英文提示词')
notes.write((root/'maps'/'prompts.txt').read_text(encoding='utf-8-sig'))
notes.cursor_set(0,character=0)
for scr in bpy.data.screens:
    for area in scr.areas:
        sp=area.spaces.active
        if area.type=='VIEW_3D' and scr.name in {'Layout','Animation','Shading','Geometry Nodes','UV Editing','Scripting'}:
            sp.overlay.show_overlays=False
            sp.show_region_toolbar=False;sp.show_region_ui=False;sp.show_gizmo=False
            sp.clip_start=.02;sp.clip_end=130.
            sp.use_local_camera=False
            sp.camera=camera
            region=sp.region_3d
            region.view_distance=10.
            region.view_location=(0,0,0)
            if scr.name=='Geometry Nodes' or (scr.name=='Animation' and area.width<650):
                region.view_rotation=Euler((.16,-.96,-.12)).to_quaternion()
                region.view_perspective='ORTHO'
            else:
                region.view_rotation=Euler((0,0,0)).to_quaternion()
                region.view_perspective='CAMERA'
                region.view_camera_offset=(0,0)
                region.view_camera_zoom=min(20.,max(-27.,50*(2*sqrt(.90*area.height/max(area.width,area.height))-sqrt(2))))
            sh=sp.shading
            sh.light='FLAT';sh.color_type='TEXTURE'
            sh.background_type='VIEWPORT';sh.background_color=(.012,.017,.033)
            sh.show_shadows=False;sh.show_object_outline=False
            sh.use_scene_world=True;sh.use_scene_lights=True
            sh.use_scene_world_render=True;sh.use_scene_lights_render=True
            sh.type='SOLID'
        if area.type=='PROPERTIES' and scr.name in {'Layout','Geometry Nodes','Animation'}:
            try:sp.context='MODIFIER'
            except Exception:pass
        if area.type=='TEXT_EDITOR':
            sp.text=guide
            sp.show_line_numbers=False;sp.show_word_wrap=True
            sp.font_size=15;sp.show_syntax_highlight=False
            sp.show_line_highlight=False;sp.top=0
        if area.type=='IMAGE_EDITOR' and scr.name in {'UV Editing','Shading'}:
            sp.image=art if scr.name=='UV Editing' else normal
        if area.type=='NODE_EDITOR' and scr.name in {'Shading','Geometry Nodes'}:
            sp.show_region_ui=False;sp.show_region_toolbar=False
for a,b in [('Layout','演示'),('Animation','运镜'),('Geometry Nodes','浮雕'),('Shading','材质'),('Scripting','说明')]:
    bpy.data.workspaces[a].name=b
run('viewport')
ctx.preferences.filepaths.file_preview_type='NONE'
ctx.preferences.filepaths.save_version=0
assert len([o for o in S.objects if o.type=='LIGHT'])==8
assert len([im for im in bpy.data.images if im.packed_file])==5
assert not list(mod.node_warnings)
assert all(not m.validate(verbose=False,clean_customdata=False) for m in bpy.data.meshes)
assert not bpy.data.libraries
final=root/'星幕巡游.blend' if not args else Path(args[0]).resolve()
if final.exists(): raise FileExistsError('Choose a new file name: '+str(final))
bpy.ops.wm.save_as_mainfile(filepath=str(final),check_existing=False,compress=True,relative_remap=False)
log('SAVED',final,final.stat().st_size)
