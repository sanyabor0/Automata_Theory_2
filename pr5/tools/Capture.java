import java.awt.*;
import java.awt.image.*;
import java.awt.event.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import javax.imageio.ImageIO;
import javax.swing.*;
import gui.grammar.*;
import gui.grammar.parse.*;
import gui.environment.*;
import grammar.*;
import grammar.parse.*;
import automata.*;
import automata.fsa.*;
class Capture {
 static Object field(Object o,String n) throws Exception {
   Class<?> c = o.getClass();
   while(c!=null){ try{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}catch(NoSuchFieldException e){c=c.getSuperclass();}}
   throw new NoSuchFieldException(n);
 }
 static void layout(Container c){c.doLayout();for(Component a:c.getComponents()) if(a instanceof Container b) layout(b);}
 static JScrollPane findTable(Container c) {
   for(Component a:c.getComponents()) {
     if(a instanceof JScrollPane x && x.getViewport().getView() instanceof JTable t && (t.getModel() instanceof LLParseTable || t.getModel() instanceof LRParseTable)) return x;
     if(a instanceof Container b){JScrollPane r=findTable(b);if(r!=null)return r;}
   }
   return null;
 }
 static void capture(JComponent pane,String out) throws Exception {
   BufferedImage img = new BufferedImage(pane.getWidth(),pane.getHeight(),BufferedImage.TYPE_INT_RGB);
   Graphics2D g=img.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,img.getWidth(),img.getHeight());pane.paint(g);g.dispose();
   ImageIO.write(img,"png",new File(out));
 }
 static void parse(JComponent pane,String input,String name) throws Exception {
   pane.setSize(1800,1200);
   for(String n:new String[]{"inputField","inputDisplay","stackDisplay","statusDisplay"}){
     JComponent c=(JComponent)field(pane,n);
     c.setFont(c.getFont().deriveFont(18f));
   }
   layout(pane);
   JScrollPane sc=findTable(pane);
   if(sc!=null){
   JTable t=(JTable)sc.getViewport().getView();
   sc.setColumnHeaderView(t.getTableHeader());
   t.setAutoResizeMode(JTable.AUTO_RESIZE_OFF);
   t.setFont(t.getFont().deriveFont(14f)); t.setRowHeight(21); t.getTableHeader().setFont(t.getTableHeader().getFont().deriveFont(14f));
   for(int i=0;i<t.getColumnCount();i++){t.getColumnModel().getColumn(i).setPreferredWidth(40);}
   }
   layout(pane);
   JSplitPane main=(JSplitPane)field(pane,"mainSplit"), top=(JSplitPane)field(pane,"topSplit"), bottom=(JSplitPane)field(pane,"bottomSplit");
   System.out.println("main "+main.getOrientation()+" top "+top.getOrientation()+" bottom "+bottom.getOrientation());
   main.setDividerLocation(440); top.setDividerLocation(720); bottom.setDividerLocation(320); layout(pane);
   JTextField in=(JTextField)field(pane,"inputField");in.setText(input);
   AbstractAction start=(AbstractAction)field(pane,"startAction"),step=(AbstractAction)field(pane,"stepAction");
   start.actionPerformed(new ActionEvent(in,ActionEvent.ACTION_PERFORMED,"Start"));
   int n=0;while(step.isEnabled() && n++<300)step.actionPerformed(new ActionEvent(in,ActionEvent.ACTION_PERFORMED,"Step"));
   System.out.println(name+": "+input+" | "+((JLabel)field(pane,"statusDisplay")).getText()+" | "+n);
   layout(pane);
   capture(pane,"images/"+name+".png");
 }
 static LRParseTable lr(Grammar gr) throws Exception {
   Grammar g=Operations.getAugmentedGrammar(gr);
   FiniteStateAutomaton dfa=new FiniteStateAutomaton();
   Map<State,Set<Production>> stateToItems=new HashMap<>();
   Map<Set<Production>,State> itemsToState=new HashMap<>();
   Set<Production> start=new HashSet<>();Production p=g.getProductions()[0];start.add(Operations.getItems(p)[0]);start=Operations.closure(g,start);
   State s=dfa.createState(new Point(0,0));dfa.setInitialState(s);stateToItems.put(s,start);itemsToState.put(start,s);
   ArrayList<State> q=new ArrayList<>();q.add(s);
   for(int i=0;i<q.size();i++){
    State from=q.get(i);Set<Production> items=stateToItems.get(from);
    String[] symbols=Operations.getCanGoto(items);Arrays.sort(symbols);
    for(String symbol:symbols){
     Set<Production> next=Operations.goTo(g,items,symbol);State to=itemsToState.get(next);
     if(to==null){to=dfa.createState(new Point(0,0));itemsToState.put(next,to);stateToItems.put(to,next);q.add(to);}
     dfa.addTransition(new FSATransition(from,to,symbol));
    }
   }
   for(State st:q) for(Object item:stateToItems.get(st)){
     Production it=(Production)item;
     if(it.getRHS().endsWith(""+Operations.ITEM_POSITION)) dfa.addFinalState(st);
   }
   System.out.println("LR states: "+q.size()+" augmented: "+p);
   return LRParseTableGenerator.generate(g,dfa,stateToItems,itemsToState,Operations.follow(gr));
 }
 public static void main(String[] args) throws Exception {
   SwingUtilities.invokeAndWait(()->{
    try{
     Grammar gr=(Grammar)new file.XMLCodec().decode(new File("Variant12_LL1.jff"),new HashMap<>());
     GrammarEnvironment env=new GrammarEnvironment(new GrammarInputPane(gr));
     LLParseTable table=LLParseTableGenerator.generate(gr);
     System.out.println("LL1 "+Operations.isLL1(gr));
     String[] ll={"a=ix","b=-(x+c)*v","c=lxxxix+-a","d=+b/xl","a=iiii","a=(b+x"};
     for(int i=0;i<ll.length;i++) parse(new LLParsePane(env,gr,table),ll[i],String.format("ll%02d",i+1));
     Grammar original=(Grammar)new file.XMLCodec().decode(new File("Variant12_SLR1.jff"),new HashMap<>());
     Grammar augmented=Operations.getAugmentedGrammar(original);
     GrammarEnvironment er=new GrammarEnvironment(new GrammarInputPane(original));
     LRParseTable lrtable=lr(original);
     int conflicts=0;
     for(int i=0;i<lrtable.getRowCount();i++)for(int j=0;j<lrtable.getColumnCount();j++)if(lrtable.getSetAt(i,j).size()>1)conflicts++;
     System.out.println("LR table rows: "+lrtable.getRowCount()+" conflicts: "+conflicts);
     String[] lr={"a=ix;b=42","b=-(x+c)*v","c=42+d;a=xl","d=+b/10","a=iiii;b=2","a=2;;b=v"};
     for(int i=0;i<lr.length;i++)parse(new LRParsePane(er,augmented,lrtable),lr[i],String.format("slr%02d",i+1));
    }catch(Exception e){e.printStackTrace();System.exit(1);}
   });
   System.exit(0);
 }
}
