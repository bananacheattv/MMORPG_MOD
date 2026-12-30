package com.mmorpg.client.model.imported;

import com.google.gson.*;
import com.mmorpg.MMORPG;
import com.mmorpg.client.model.BlockbenchAnimations;
import net.minecraft.client.Minecraft;
import net.minecraft.client.animation.KeyframeAnimation;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import java.util.*;

/** Blockbench geometry with original per-face UVs, cube pivots and UUID-addressed animation bones. */
public final class ImportedModel extends EntityModel<LivingEntityRenderState> {
    private final Map<String, KeyframeAnimation> animations = new HashMap<>();
    private final Map<String, Float> lengths = new HashMap<>();
    /** Duree en secondes d'un clip (0 s'il n'existe pas). */
    public float clipLength(String name) { return lengths.getOrDefault(name, 0f); }
    public final Identifier texture;
    private final ModelPart head;
    private final Map<String,ModelPart> standBones=new HashMap<>();
    public ImportedModel(String kind, String key) { this(kind, key, read(kind, key),false); }
    public ImportedModel(String kind,String key,boolean emissiveOnly){this(kind,key,read(kind,key),emissiveOnly);}
    /** Vrai si le modele dessine au moins une face (un modele de lueur sans partie lumineuse est vide). */
    public final boolean hasGeometry;
    private ImportedModel(String kind, String key, JsonObject data,boolean emissiveOnly) {
        super(build(data, kind, emissiveOnly), ImportedModel::typeFor);
        boolean any=false;for(ModelPart p:allParts())any|=!p.isEmpty();hasGeometry=any;
        for(String name:new String[]{"head","body","arm_-1","arm_1","leg_-1","leg_1","mouth"}){String id=null;for(String alias:boneAliases(name)){id=findNamed(data.getAsJsonArray("parts"),alias);if(id!=null)break;}if(id!=null)standBones.put(name,root().createPartLookup().apply(id));}
        String headId=findHead(data.getAsJsonArray("parts"));head=headId==null?null:root().createPartLookup().apply(headId);
        texture = data.has("texture")?Identifier.parse(data.get("texture").getAsString()):MMORPG.id("textures/imported/" + kind + "/" + key + ".png");
        for (var value : data.getAsJsonArray("animations")) {
            var a = value.getAsJsonObject();
            var def = BlockbenchAnimations.parse(new String[]{a.get("tracks").getAsString()},
                    a.get("length").getAsFloat(), a.get("loop").getAsBoolean());
            animations.put(a.get("name").getAsString(), def.bake(root()));
            lengths.put(a.get("name").getAsString(), a.get("length").getAsFloat());
        }
    }
    /** Type de rendu du modele pour sa texture : decoupe opaque si possible (regroupee, sans tri), sinon translucide. */
    public RenderType modelType(){return typeFor(texture);}
    private static final Map<Identifier,Boolean> OPAQUE=new HashMap<>();
    private static Object opaqueOwner;
    /**
     * Une texture sans pixel semi-transparent n'a pas besoin du rendu translucide : la decoupe (alpha 0 ou 1) donne la meme image,
     * mais les modeles d'une meme texture partent en un seul envoi et leurs faces ne sont plus triees a chaque image.
     */
    private static synchronized RenderType typeFor(Identifier texture){
        var manager=Minecraft.getInstance().getResourceManager();
        if(opaqueOwner!=manager){OPAQUE.clear();opaqueOwner=manager;}
        boolean opaque=OPAQUE.computeIfAbsent(texture,t->{
            try(var in=manager.open(t);var image=com.mojang.blaze3d.platform.NativeImage.read(in)){
                for(int pixel:image.getPixels()){int a=pixel>>>24;if(a>25&&a<255)return false;}   // sous 0.1 d'alpha, le pixel est ecarte dans les deux rendus
                return true;
            }catch(Exception e){return false;}
        });
        return opaque?RenderTypes.entityCutout(texture):RenderTypes.entityTranslucent(texture);
    }
    private static ModelPart build(JsonObject data,String kind,boolean emissiveOnly){
        ModelPart root=root(data, kind.equals("cosmetics") ? 0 : 24,emissiveOnly);
        return kind.equals("props")&&data.getAsJsonArray("animations").isEmpty()?flatten(root):root;
    }
    /**
     * Decor sans animation : toutes les faces sont ramenees dans le repere de la racine, en une seule piece.
     * Le rendu ne parcourt plus la hierarchie d'os (une matrice et un quaternion par os et par image).
     */
    private static ModelPart flatten(ModelPart root){
        List<ModelPart.Cube> cubes=new ArrayList<>();
        root.visit(new com.mojang.blaze3d.vertex.PoseStack(),(pose,path,index,cube)->{
            for(int i=0;i<cube.polygons.length;i++){
                var polygon=cube.polygons[i];var vertices=new ModelPart.Vertex[polygon.vertices().length];
                for(int v=0;v<vertices.length;v++){var old=polygon.vertices()[v];var p=pose.pose().transformPosition(old.worldX(),old.worldY(),old.worldZ(),new org.joml.Vector3f());vertices[v]=new ModelPart.Vertex(p.x*16,p.y*16,p.z*16,old.u(),old.v());}
                var normal=pose.transformNormal(polygon.normal(),new org.joml.Vector3f());
                var flat=new ModelPart.Cube(0,0,0,0,0,1,1,1,0,0,0,false,64,64,java.util.Set.of(Direction.NORTH));flat.polygons[0]=new ModelPart.Polygon(vertices,normal);cubes.add(flat);
            }
        });
        return new ModelPart(cubes,Map.of());
    }
    private static String findNamed(JsonArray nodes,String name){for(var node:nodes){var n=node.getAsJsonObject();if(n.has("name")&&n.get("name").getAsString().equals(name))return n.get("uuid").getAsString();if(n.has("children")){String id=findNamed(n.getAsJsonArray("children"),name);if(id!=null)return id;}}return null;}
    /** Noms alternatifs des os (modeles importes Blockbench varies) pour la pose assise/armor stand. */
    private static String[] boneAliases(String name){
        return switch(name){
            case "arm_-1"->new String[]{"arm_-1","rightArm","RightArm","r_arm","bipedRightArm"};
            case "arm_1"->new String[]{"arm_1","leftArm","LeftArm","l_arm","bipedLeftArm"};
            case "leg_-1"->new String[]{"leg_-1","rightLeg","RightLeg","r_leg","bipedRightLeg"};
            case "leg_1"->new String[]{"leg_1","leftLeg","LeftLeg","l_leg","bipedLeftLeg"};
            case "body"->new String[]{"body","Body","bipedBody"};
            default->new String[]{name};
        };
    }
    private void poseBone(String name,net.minecraft.core.Rotations rotation){var p=standBones.get(name);if(p!=null){p.xRot+=(float)Math.toRadians(rotation.x());p.yRot+=(float)Math.toRadians(rotation.y());p.zRot+=(float)Math.toRadians(rotation.z());}}
    private static String findHead(JsonArray nodes){
        for(var node:nodes){var value=node.getAsJsonObject();if(value.has("name")&&value.get("name").getAsString().equals("head"))return value.get("uuid").getAsString();
            if(value.has("children")){String nested=findHead(value.getAsJsonArray("children"));if(nested!=null)return nested;}}
        return null;
    }
    /** Cache des geometries lues : un meme modele (ex. rendu + lueur, ou plusieurs rendus d'un meme PNJ) n'est lu et analyse qu'une fois. Vide apres un rechargement des ressources. */
    private static final Map<String, JsonObject> GEOMETRY = new HashMap<>();
    private static Object cacheOwner;
    public static int geometryHits, geometryMisses;

    private static synchronized JsonObject read(String kind, String key) {
        var manager = Minecraft.getInstance().getResourceManager();
        if (cacheOwner != manager) { GEOMETRY.clear(); cacheOwner = manager; }          // rechargement des ressources : nouveau gestionnaire
        var id = MMORPG.id("bbmodels/" + kind + "/" + key + ".json");
        String k = id.toString();
        JsonObject cached = GEOMETRY.get(k);
        if (cached != null) { geometryHits++; return cached; }
        try (var reader = manager.openAsReader(id)) {
            JsonObject data = JsonParser.parseReader(reader).getAsJsonObject();
            geometryMisses++;
            GEOMETRY.put(k, data);
            return data;
        } catch (Exception e) { throw new IllegalStateException("Invalid imported model: " + id, e); }
    }
    private static float[] vec(JsonObject j, String key) {
        float[] v = new float[3];
        if (j.has(key)) for (int i = 0; i < 3; i++) v[i] = j.getAsJsonArray(key).get(i).getAsFloat();
        return v;
    }
    private static ModelPart root(JsonObject data, float y,boolean emissiveOnly) {
        Map<String, ModelPart> children = new LinkedHashMap<>();
        var res = data.getAsJsonObject("resolution");
        for (var e : data.getAsJsonArray("parts")) {
            var n = e.getAsJsonObject();
            children.put(n.get("uuid").getAsString(), part(n, new float[3], res, y,emissiveOnly));
        }
        return new ModelPart(List.of(), children);
    }
    private static ModelPart part(JsonObject n, float[] parent, JsonObject res, float rootY,boolean emissiveOnly) {
        float[] origin = vec(n, "origin"), rotation = vec(n, "rotation");
        Map<String, ModelPart> children = new LinkedHashMap<>();
        List<ModelPart.Cube> cubes = new ArrayList<>();
        if (n.has("children")) {
            for (var e : n.getAsJsonArray("children")) {
                var c = e.getAsJsonObject();
                children.put(c.get("uuid").getAsString(), part(c, origin, res, 0,emissiveOnly));
            }
        } else if(!emissiveOnly||(n.has("emissive")&&n.get("emissive").getAsBoolean())) {
            if(n.has("vertices"))for(var face:n.getAsJsonObject("faces").entrySet())cubes.add(meshFace(n,face.getValue().getAsJsonObject(),origin,res));
            else cubes.add(cube(n,origin,res));
        }
        ModelPart part = new ModelPart(cubes, children);
        // branche sans aucune face (frequent dans les modeles de lueur) : cachee, donc plus parcourue au rendu
        boolean drawn = !cubes.isEmpty();
        for (ModelPart child : children.values()) drawn |= child.visible;
        part.visible = drawn;
        var pose = PartPose.offsetAndRotation(parent[0] - origin[0], parent[1] - origin[1] + rootY,
                origin[2] - parent[2], (float)Math.toRadians(-rotation[0]),
                (float)Math.toRadians(-rotation[1]), (float)Math.toRadians(rotation[2]));
        part.setInitialPose(pose); part.loadPose(pose);
        return part;
    }
    private static ModelPart.Cube cube(JsonObject n, float[] o, JsonObject res) {
        float[] a = vec(n,"from"), b = vec(n,"to");
        float grow = n.has("inflate") ? n.get("inflate").getAsFloat() : 0;
        var faces = n.getAsJsonObject("faces");
        Set<Direction> visible = EnumSet.noneOf(Direction.class);
        for (Direction d : Direction.values()) {
            String face = originalFace(d);
            if (faces.has(face) && !faces.getAsJsonObject(face).get("texture").isJsonNull()) visible.add(d);
        }
        var cube = new ModelPart.Cube(0,0,o[0]-b[0],o[1]-b[1],a[2]-o[2],b[0]-a[0],b[1]-a[1],b[2]-a[2],
                grow,grow,grow,false,64,64,visible);
        int i = 0;
        for (Direction d : new Direction[]{Direction.DOWN,Direction.UP,Direction.WEST,Direction.NORTH,Direction.EAST,Direction.SOUTH}) {
            if (!visible.contains(d)) continue;
            String face = originalFace(d);
            var f = faces.getAsJsonObject(face);
            var uv = f.getAsJsonArray("uv");
            var polygon = cube.polygons[i];
            var vertices = polygon.vertices();
            for (int v = 0; v < vertices.length; v++) {
                var vertex = vertices[v];
                float x = ratio(o[0]-vertex.x(),a[0]-grow,b[0]+grow);
                float y = ratio(o[1]-vertex.y(),a[1]-grow,b[1]+grow);
                float z = ratio(vertex.z()+o[2],a[2]-grow,b[2]+grow);
                float u = switch(face) { case "north" -> 1-x; case "east" -> 1-z; case "west" -> z; default -> x; };
                float vv = switch(face) { case "up" -> z; case "down" -> 1-z; default -> 1-y; };
                int turns = f.has("rotation") ? Math.floorMod(f.get("rotation").getAsInt()/90,4) : 0;
                for (int r=0;r<turns;r++) { float old=u;u=vv;vv=1-old; }
                vertices[v] = vertex.remap((uv.get(0).getAsFloat() + u*(uv.get(2).getAsFloat()-uv.get(0).getAsFloat()))/res.get("width").getAsFloat(),
                        (uv.get(1).getAsFloat() + vv*(uv.get(3).getAsFloat()-uv.get(1).getAsFloat()))/res.get("height").getAsFloat());
            }
            i++;
        }
        return cube;
    }
    /** Native polygon faces: triangulated/quadrilateral Blockbench meshes, with their own UVs and true normals. */
    private static ModelPart.Cube meshFace(JsonObject mesh,JsonObject face,float[] origin,JsonObject resolution){
        var names=face.getAsJsonArray("vertices");if(names.size()<3||names.size()>4)throw new IllegalStateException("Aeloria mesh face must have three or four vertices");
        var vertices=new ModelPart.Vertex[4];var positions=new org.joml.Vector3f[3];
        for(int i=0;i<4;i++){int index=Math.min(i,names.size()-1);String key=names.get(index).getAsString();var p=mesh.getAsJsonObject("vertices").getAsJsonArray(key);var uv=face.getAsJsonObject("uv").getAsJsonArray(key);
            float x=origin[0]-p.get(0).getAsFloat(),y=origin[1]-p.get(1).getAsFloat(),z=p.get(2).getAsFloat()-origin[2];
            vertices[i]=new ModelPart.Vertex(x,y,z,uv.get(0).getAsFloat()/resolution.get("width").getAsFloat(),uv.get(1).getAsFloat()/resolution.get("height").getAsFloat());if(i<3)positions[i]=new org.joml.Vector3f(x,y,z);
        }
        var normal=new org.joml.Vector3f(positions[1]).sub(positions[0]).cross(new org.joml.Vector3f(positions[2]).sub(positions[0]));if(normal.lengthSquared()<1e-10f)normal.set(0,1,0);else normal.normalize();
        var cube=new ModelPart.Cube(0,0,0,0,0,1,1,1,0,0,0,false,64,64,java.util.Set.of(Direction.NORTH));cube.polygons[0]=new ModelPart.Polygon(vertices,normal);return cube;
    }
    private static float ratio(float v,float a,float b) { return b==a?0:(v-a)/(b-a); }
    private static String originalFace(Direction d) {
        return switch(d) { case UP -> "down";case DOWN -> "up";case EAST -> "west";case WEST -> "east";default -> d.getName(); };
    }
    private void animate(String name,float time,float weight) {
        var animation=animations.get(name);
        if(animation!=null && weight>0) animation.apply((long)(time*50),weight);
    }
    @Override public void setupAnim(LivingEntityRenderState state) {
        super.setupAnim(state);
        if(state instanceof ChestAnimState chest){if(chest.ticks>=0)animate("chest",chest.ticks,1);else animate("idle",0,1);return;}
        if(state instanceof net.minecraft.client.renderer.entity.state.ArmorStandRenderState stand){poseBone("head",stand.headPose);poseBone("body",stand.bodyPose);poseBone("arm_1",stand.leftArmPose);poseBone("arm_-1",stand.rightArmPose);poseBone("leg_1",stand.leftLegPose);poseBone("leg_-1",stand.rightLegPose);return;}

        if(state instanceof com.mmorpg.client.model.mount.MountRenderer.State m && m.flying && animations.containsKey("fly")) {
            animate("fly",state.ageInTicks,1);
            return;
        }
        // The capture crystal is moved by the server, but its orbit must never blend out into a walking animation.
        float moving = state instanceof com.mmorpg.client.model.ArenaCrystalRenderer.State?0:Math.min(1,state.walkAnimationSpeed*3);
        animate("idle",state.ageInTicks,1-moving);
        String move=animations.containsKey("walk")?"walk":animations.containsKey("fly")?"fly":"slither";
        animate(move,state.ageInTicks,moving);
        if(state instanceof ClassicMobRenderer.State s){if(s.attackTicks>=0&&s.clip!=null)animate(s.clip,s.attackTicks,1);if(head!=null){head.yRot+=state.yRot*(float)Math.PI/180;head.xRot+=state.xRot*(float)Math.PI/180;}}
        if(state instanceof com.mmorpg.client.model.YggdrasilRenderer.State s){if(s.attackTicks>=0&&s.clip!=null)animate(s.clip,s.attackTicks,1);if(s.phase>=2){var rootPart=root();rootPart.zRot+=(float)Math.sin(state.ageInTicks*.08)*.012f*(s.phase-1);}}
        if(state instanceof AuthoredNpcRenderer.State s&&s.sitting){poseBone("leg_-1",new net.minecraft.core.Rotations(-81,-10,0));poseBone("leg_1",new net.minecraft.core.Rotations(-81,10,0));poseBone("arm_-1",new net.minecraft.core.Rotations(-36,0,0));poseBone("arm_1",new net.minecraft.core.Rotations(-36,0,0));}
        if((state instanceof HubGuideRenderer.State||state instanceof AuthoredNpcRenderer.State)&&head!=null){head.yRot+=state.yRot*(float)Math.PI/180;head.xRot+=state.xRot*(float)Math.PI/180;}
        if(state instanceof AuthoredMasterRenderer.State s){if(head!=null){head.yRot+=state.yRot*(float)Math.PI/180;head.xRot+=state.xRot*(float)Math.PI/180;}if(s.presenting>=0)animate("cast",s.presenting,1);}
        if(state instanceof AuthoredNpcRenderer.State s&&s.talkWeight>0)talk(s.talk,s.talkWeight);
        if(state.deathTime>0)animate("death",state.deathTime,1);
    }
    /** Parole : hochements de tête, geste de la main libre, et bouche (os « mouth ») qui s'ouvre par syllabes. */
    private void talk(float t,float w){
        var h=standBones.get("head");
        if(h!=null){h.xRot+=w*(float)(.07*Math.sin(t*7.3)+.04*Math.sin(t*3.1));h.yRot+=w*(float)(.07*Math.sin(t*2.2));h.zRot+=w*(float)(.035*Math.sin(t*1.7));}
        var free=standBones.get("arm_1");
        if(free!=null){free.xRot-=w*(float)(.75+.25*Math.sin(t*3.4)+.12*Math.sin(t*6.1));free.yRot+=w*(float)(.2*Math.sin(t*1.9));free.zRot-=w*(float)(.14+.08*Math.sin(t*2.6));}
        var other=standBones.get("arm_-1");
        if(other!=null)other.xRot-=w*(float)(.12+.07*Math.sin(t*2.8+1.5));
        var mouth=standBones.get("mouth");
        double syllable=Math.sin(t*21)+Math.sin(t*12.7);
        if(mouth!=null&&syllable>-.3){mouth.z-=.15F;mouth.yScale=syllable>.7?1.5F:1F;}
    }
}
