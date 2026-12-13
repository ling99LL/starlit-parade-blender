"""Lightweight opening view. Does not change the graph or any render settings."""
import bpy
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            sh=area.spaces.active.shading
            sh.type='SOLID'
            sh.light='FLAT'
            sh.color_type='TEXTURE'
            sh.show_shadows=False
            sh.show_object_outline=False
for mat in bpy.data.materials:
    if not mat.node_tree:continue
    nodes=mat.node_tree.nodes
    if mat.name.startswith('01'):
        # Show the clean background in Workbench so the original birds are not duplicated.
        for n in nodes:
            if n.type=='TEX_IMAGE':
                n.select=n.image.name.startswith('05')
                if n.select:nodes.active=n
    elif '夜空' in mat.name:
        mat.diffuse_color=(.009,.011,.042,1.)
    elif mat.name.startswith(('02','03')):
        continue
    else:
        for ndv in nodes:
            if ndv.type=='BSDF_PRINCIPLED':mat.diffuse_color=ndv.inputs['Base Color'].default_value
            if ndv.type=='EMISSION':mat.diffuse_color=ndv.inputs[0].default_value
for text in bpy.data.texts:
    if not text.name.startswith('00'):continue
    guide_string=text.as_string()
    if '轻量预览' not in guide_string:
        guide_string=guide_string.replace('在相机视图里按空格预览。','打开时为实体着色的轻量预览，空格播放运动。视口使用补底图，实际渲染会保留原画。\n两段成片在 renders 目录，完整灯光请看 MP4。')
        guide_string=guide_string.replace('按 F12 渲染一帧，Ctrl + F12 输出 MP4 到工程旁的 renders 目录。','成片使用 CPU 读取本工程的运动和灯光计算，EEVEE 的高光、辉光和抗锯齿会略有不同。\n可先查看项目内的 MP4。重新导出请参考 README 的 CPU 复现步骤或使用 Blender 的 EEVEE。')
        text.clear();text.write(guide_string);text.cursor_set(0,character=0)
