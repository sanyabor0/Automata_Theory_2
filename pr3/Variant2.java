import java.util.*;

public class Variant2 {
    // Formal PDA: M=(Q, Sigma, Gamma, delta, q0, Z, F).
    private record Transition(int from, String read, String pop, int to, String push) {}
    private record Config(int state, int pos, String stack) {}
    private record Machine(Set<Integer> states, Set<Character> alphabet,
                           Set<Character> stackAlphabet, List<Transition> delta,
                           int initial, String initialStack, Set<Integer> finals) {}
    private static final Set<Character> SIGMA = Set.of('a','b');
    private static final Machine LITERAL = new Machine(Set.of(0,1), SIGMA,
        Set.of('Z'), List.of(), 0, "Z", Set.of(1));

    // Optional interpretation: odd-length palindromes u x u^R.
    private static final Machine ODD = new Machine(Set.of(0,1,2), SIGMA,
        Set.of('a','b','Z'),
        List.of(new Transition(0,"a","",0,"a"), new Transition(0,"b","",0,"b"),
                new Transition(0,"a","",1,""), new Transition(0,"b","",1,""),
                new Transition(1,"a","a",1,""), new Transition(1,"b","b",1,""),
                new Transition(1,"","Z",2,"Z")),
        0,"Z",Set.of(2));

    // BFS of configurations, acceptance by final state with entire input consumed.
    private static List<Config> run(Machine m, String input) {
        for (char c : input.toCharArray()) if (!m.alphabet.contains(c)) return List.of();
        Config start = new Config(m.initial,0,m.initialStack);
        Deque<Config> queue = new ArrayDeque<>();
        Map<Config,Config> parent = new HashMap<>();
        queue.add(start); parent.put(start,null);
        while (!queue.isEmpty()) {
            Config c = queue.removeFirst();
            if (c.pos == input.length() && m.finals.contains(c.state)) {
                List<Config> trace = new ArrayList<>();
                for (Config p=c;p!=null;p=parent.get(p)) trace.add(p);
                Collections.reverse(trace); return trace;
            }
            for (Transition t : m.delta) {
                if (t.from != c.state || !input.startsWith(t.read,c.pos)
                        || !c.stack.startsWith(t.pop)) continue;
                Config next = new Config(t.to,c.pos+t.read.length(),
                        t.push+c.stack.substring(t.pop.length()));
                if (!parent.containsKey(next)) { parent.put(next,c); queue.addLast(next); }
            }
        }
        return List.of();
    }
    private static void selfTest() {
        int count=0;
        for(int n=0;n<=12;n++) for(int mask=0;mask<(1<<n);mask++){
            StringBuilder sb=new StringBuilder(); for(int i=0;i<n;i++)sb.append((mask&(1<<i))==0?'a':'b');
            String w=sb.toString();
            boolean expected=n%2==1 && w.contentEquals(new StringBuilder(w).reverse());
            if (!run(LITERAL,w).isEmpty() || (!run(ODD,w).isEmpty())!=expected)
                throw new AssertionError(w);
            count++;
        }
        System.out.println("OK: "+count+" words");
    }
    public static void main(String[] args) {
        if (args.length>0 && args[0].equals("--test")) { selfTest(); return; }
        Machine m=args.length>0 && args[0].equals("--odd")?ODD:LITERAL;
        Scanner scanner=new Scanner(System.in);
        while(scanner.hasNextLine()) {
            String w=scanner.nextLine();
            List<Config> trace=run(m,w);
            System.out.println("Input: "+(w.isEmpty()?"λ":w));
            for(Config c:trace) {
                String rest=w.substring(c.pos);
                System.out.printf("(q%d, %s, %s)%n",c.state,rest.isEmpty()?"λ":rest,c.stack);
            }
            System.out.println(trace.isEmpty()?"Reject":"Accept");
        }
    }
}
