import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
public final class GenerateSaveTypes {
 static final Set<Class<?>> classes=new TreeSet<>(Comparator.comparing(Class::getName));
 static final Set<Class<?>> arrays=new TreeSet<>(Comparator.comparing(Class::getName));
 static void walk(Type t){
  if(t instanceof ParameterizedType){for(Type x:((ParameterizedType)t).getActualTypeArguments())walk(x);return;}
  if(!(t instanceof Class))throw new IllegalStateException("unknown generic "+t);
  Class<?> c=(Class<?>)t;
  if(c.isArray()){arrays.add(c);walk(c.getComponentType());return;}
  if(c.isPrimitive()||c.getName().startsWith("java."))return;
  if(!classes.add(c)||c.isEnum())return;
  if(c.getSuperclass()!=Object.class||!Serializable.class.isAssignableFrom(c))throw new IllegalStateException("unsupported save class "+c);
  for(Field f:fields(c)){if(!Modifier.isPublic(f.getModifiers()))throw new IllegalStateException("nonpublic field "+f);walk(f.getGenericType());}
 }
 static List<Field> fields(Class<?> c){
  List<Field> out=new ArrayList<>();
  for(Field f:c.getDeclaredFields())if(!Modifier.isStatic(f.getModifiers())&&!Modifier.isTransient(f.getModifiers()))out.add(f);
  out.sort(Comparator.comparing(Field::getName));return out;
 }
 static String name(Class<?> c){return c.getCanonicalName();}
 static String method(Class<?> c){
  if(c==int.class)return "Int";if(c==long.class)return "Long";if(c==short.class)return "Short";if(c==byte.class)return "Byte";if(c==boolean.class)return "Boolean";if(c==float.class)return "Float";if(c==double.class)return "Double";if(c==char.class)return "Char";throw new IllegalArgumentException(c.toString());
 }
 static String arrayExpr(Class<?> a){
  int dim=0;while(a.isArray()){dim++;a=a.getComponentType();}
  return "new "+name(a)+"[n]"+"[]".repeat(dim-1);
 }
 static String hex(byte[] data){StringBuilder s=new StringBuilder();for(byte b:data)s.append(String.format("%02x",b&255));return s.toString();}
 public static void main(String[] args)throws Exception{
  for(String root:new String[]{"owl_var_objects.PlayerSaveData","owl_var_objects.SaveMapFromGame","owl_var_objects.SaveFileNamesAndCharLastSave"})walk(Class.forName(root,false,GenerateSaveTypes.class.getClassLoader()));
  List<Class<?>> all=new ArrayList<>(Arrays.asList(String.class,Integer.class,Long.class,Short.class,Byte.class,Boolean.class,Float.class,Double.class,Character.class,ArrayList.class,LinkedList.class));
  all.addAll(arrays);all.addAll(classes);
  StringBuilder schema=new StringBuilder(),types=new StringBuilder(),write=new StringBuilder(),read=new StringBuilder(),alloc=new StringBuilder();
  int id=0;
  for(Class<?> c:all){
   id++;String n=name(c);
   schema.append(id).append(" ").append(c.getName()).append("\n");
   types.append("  if(c==").append(n).append(".class)return ").append(id).append(";\n");
   write.append(" case ").append(id).append(": { ").append(n).append(" v=(").append(n).append(")o;\n");
   read.append(" case ").append(id).append(": {\n");
   if(c==String.class){write.append(" s.text(v);");read.append(" String v=s.text();s.register(v);return v;");}
   else if(c==Integer.class||c==Long.class||c==Short.class||c==Byte.class||c==Boolean.class||c==Float.class||c==Double.class||c==Character.class){
    String m=c==Character.class?"Char":c==Integer.class?"Int":c.getSimpleName();
    write.append(" s.out.write"+m+"(v);");read.append(" "+n+" v=new "+n+"(s.in.read"+m+"());s.register(v);return v;");
   }else if(c==ArrayList.class||c==LinkedList.class){
    write.append(" s.count(v.size());for(Object x:v)s.writeObject(x);");read.append(" int n=s.count();"+n+" v=new "+n+"();s.register(v);for(int i=0;i<n;i++)v.add(s.readObject());return v;");
   }else if(c.isArray()){
    Class<?> component=c.getComponentType();write.append(" s.count(v.length);");read.append(" int n=s.count();"+n+" v="+arrayExpr(c)+";s.register(v);");
    if(component.isPrimitive()){String m=method(component);write.append(" for("+name(component)+" x:v)s.out.write"+m+"(x);");read.append(" for(int i=0;i<n;i++)v[i]=s.in.read"+m+"();return v;");}
    else{write.append(" for(Object x:v)s.writeObject(x);");read.append(" for(int i=0;i<n;i++)v[i]=("+name(component)+")s.readObject();return v;");}
   }else if(c.isEnum()){
    write.append(" s.text(v.name());");read.append(" "+n+" v="+n+".valueOf(s.text());s.register(v);return v;");
   }else{
    boolean quest=c.getName().equals("quests.QuestID_andStateObj");
    if(!quest){alloc.append(c.getName().replace('.','/')).append("\n");read.append(" "+n+" v=new "+n+"((Allocate)null);s.register(v);\n");}
    List<Field> fs=fields(c);
    for(Field f:fs){
     Class<?> ft=f.getType();String fn=f.getName();
     schema.append(" ").append(fn).append(":").append(ft.getName()).append("\n");
     if(Modifier.isFinal(f.getModifiers())&&!quest)throw new IllegalStateException("final "+f);
     if(ft.isPrimitive()){
      write.append(" s.out.write"+method(ft)+"(v."+fn+");\n");
      if(!quest)read.append(" v."+fn+"=s.in.read"+method(ft)+"();\n");
     }else{
      write.append(" s.writeObject(v."+fn+");\n");
      if(!quest)read.append(" v."+fn+"=("+name(ft)+")s.readObject();\n");
     }
    }
    if(quest)read.append(" int id=s.in.readInt(),state=s.in.readInt(); "+n+" v=new "+n+"(id,state);s.register(v);return v;");
    else read.append(" return v;");
   }
   write.append(" return;}\n");read.append(" }\n");
  }
  String fingerprint=hex(MessageDigest.getInstance("SHA-256").digest(schema.toString().getBytes(StandardCharsets.UTF_8)));
  String source="package digital33.save;\nimport java.io.*;import java.util.*;\n@SuppressWarnings({\"rawtypes\",\"unchecked\",\"deprecation\"})\nfinal class SaveTypes {\n static final String SCHEMA=\""+fingerprint+"\";\n static int type(Object o){Class<?> c=o.getClass();\n"+types+" return 0;}\n static void write(SaveOutput s,int type,Object o)throws IOException{switch(type){\n"+write+" default:throw new IOException(\"unsupported type \"+type);}}\n static Object read(SaveInput s,int type)throws IOException,ClassNotFoundException{switch(type){\n"+read+" default:throw new IOException(\"unsupported type \"+type);}}\n}\n";
  Files.writeString(Paths.get(args[0]),source);Files.writeString(Paths.get(args[1]),schema.toString());Files.writeString(Paths.get(args[2]),alloc.toString());
  System.out.println("Schema "+fingerprint+" classes="+classes.size()+" arrays="+arrays.size()+" types="+all.size());
 }
}
