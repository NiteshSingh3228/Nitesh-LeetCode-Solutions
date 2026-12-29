import java.util.Scanner;

class GFG {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();

        int sum =0;
        for(int i =0 ; i< n ; i++){
            int nums= i+1;
            sum+=nums;
        }
        System.out.println(sum);
     sc.close();
    }
}