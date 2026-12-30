import automata.*;
import automata.turing.*;
import file.XMLCodec;
import gui.environment.*;
import gui.sim.*;
import gui.viewer.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
import javax.swing.*;

class CaptureTM {
    static TuringMachine load(String name) throws Exception {
        return (TuringMachine)new XMLCodec().decode(new File(name),new HashMap<>());
    }
    static void layout(Container c) {
        c.doLayout();
        if(c instanceof Environment e){layout(e.tabbed);return;}
        for (Component a:c.getComponents()) if(a instanceof Container b) layout(b);
    }
    static <T> T find(Container c, Class<T> cls) {
        if(cls.isInstance(c)) return cls.cast(c);
        for(Component child:c.getComponents()) if(child instanceof Container b) {
            T v=find(b,cls); if(v!=null)return v;
        }
        return null;
    }
    static void save(JComponent pane,String file,int width,int height) throws Exception {
        pane.setSize(width,height); layout(pane);
        BufferedImage im=new BufferedImage(width*2,height*2,BufferedImage.TYPE_INT_RGB);
        Graphics2D g=im.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,width*2,height*2);g.scale(2,2);
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        pane.paint(g);g.dispose();
        ImageIO.write(im,"png",new File("images/"+file+".png"));
    }
    static void graph(TuringMachine m,String name,int width,int height)throws Exception {
        AutomatonPane pane=new AutomatonPane(new AutomatonDrawer(m), true);
        pane.setSize(width,height);layout(pane);
        save(pane,name,width,height);
    }
    static void run(TuringMachine m,String input,String name,int[] intermediate,String expected) throws Exception {
        TMSimulator sim=new TMSimulator(m);
        Configuration[] initial=sim.getInitialConfigurations(new String[]{input,""});
        AutomatonEnvironment env=new AutomatonEnvironment(m);
        gui.editor.EditorPane editor=new gui.editor.EditorPane(m);
        env.add(editor,"Editor");
        SimulatorPane pane=new SimulatorPane(m,sim,initial,env,false);
        env.add(pane,"Simulate");
        env.setActive(pane);
        JSplitPane split=find(pane,JSplitPane.class);
        ConfigurationPane conf=find(pane,ConfigurationPane.class);
        ControlPanel controls=find(pane,ControlPanel.class);
        ConfigurationController controller=controls.getController();
        // Keep the genuine JFLAP simulation controls, and enlarge the configuration area
        // so two tapes can be seen fully without a desktop capture.
        conf.setLayout(new GridLayout(0,2));
        env.setSize(1350,1020);layout(env);
        split.setDividerLocation(815);layout(pane);
        int step=0;
        Set<Integer> checkpoints=new HashSet<>();
        for(int i:intermediate)checkpoints.add(i);
        if(checkpoints.contains(0))save(env,name+"_step00",1350,1020);
        while(true){
            Configuration[] all=conf.getConfigurations();
            if(all.length==1 && all[0].isAccept())break;
            Configuration[] valid=conf.getValidConfigurations();
            if(valid.length!=1)throw new IllegalStateException("non-single configuration, step "+step+": "+valid.length);
            TMConfiguration c=(TMConfiguration)valid[0];
            if(c.isAccept())break;
            controller.step(false);
            TMConfiguration after=(TMConfiguration)conf.getConfigurations()[0];
            if(after.isHalted()){
                // JFLAP's deterministic two-tape simulator sets halted first; the
                // following step paints the nonfinal configuration red.
                controller.step(false);break;
            }
            step++;
            if(checkpoints.contains(step))save(env,name+"_step"+String.format("%02d",step),1350,1020);
            if(step>1000)throw new IllegalStateException("step cap");
        }
        TMConfiguration result=(TMConfiguration)conf.getConfigurations()[0];
        boolean accepted=result.isAccept();
        String tape1=result.getTapes()[0].getContents(), tape2=result.getTapes()[1].getContents();
        System.out.printf("%s | input=%s | %s | steps=%d | state=%s | tape1=%s | tape2=%s%n",
                name,input.isEmpty()?"lambda":input,accepted?"Accepted":"Rejected",step,result.getCurrentState().getName(),tape1,tape2);
        if(expected!=null && (!accepted||!result.getTapes()[0].getOutput().equals(expected))) throw new IllegalStateException("wrong result");
        if(expected==null){
            int n=input.length()/3;
            String w=input.substring(0,n);
            boolean belong=n>0&&input.equals(w+w+new StringBuilder(w).reverse());
            if(accepted!=belong)throw new IllegalStateException("recognizer mismatch");
        }
        save(env,name,1350,1020);
    }
    public static void main(String[] args) throws Exception {
        SwingUtilities.invokeAndWait(()->{
            try {
                Universe.curProfile.setAcceptByFinalState(true);
                Universe.curProfile.setAcceptByHalting(false);
                TuringMachine r=load("Variant12_TM_recognizer.jff");
                TuringMachine f=load("Variant12_TM_mod5.jff");
                graph(r,"rec_graph",1350,760);
                graph(f,"mod_graph",1350,1020);
                if(args.length>0&&args[0].equals("graphs"))return;
                if(args.length>0&&args[0].equals("preview")){
                    run(r,"ababba","rec03",new int[]{},null);
                    run(f,"-1","mod06",new int[]{0,2},"1111");
                    return;
                }
                String[] words={"aaa","bbb","ababba","abaabaaba","","ab","ababab","aabbaa"};
                for(int i=0;i<words.length;i++)run(r,words[i],String.format("rec%02d",i+1),new int[]{},null);
                int[] nums={0,1,4,5,7,-1,-5,-7};
                for(int i=0;i<nums.length;i++){
                    int x=nums[i],res=Math.floorMod(x,5);
                    String input=x==0?"0":(x<0?"-":"")+"1".repeat(Math.abs(x));
                    String output=res==0?"0":"1".repeat(res);
                    run(f,input,String.format("mod%02d",i+1),x==-7?new int[]{0,4,8}:new int[]{},output);
                }
            }catch(Throwable e){e.printStackTrace();System.exit(1);}
        });
        System.exit(0);
    }
}
