import java.util.ArrayList;
import java.util.List;
import java.util.NoSuchElementException;

/**
 * Power-of-two max heap (Walmart Forage — Task 1: Advanced Data Structures).
 *
 * A d-ary max heap where each parent has up to 2^power children.
 * The exponent ("power") is a constructor parameter, so the same class
 * works as a binary heap (power = 1, 2 children), a 4-ary heap
 * (power = 2, 4 children), an 8-ary heap (power = 3), and so on.
 *
 * Heap property: every parent is >= all of its children, so the maximum
 * element is always at the root (index 0).
 *
 * Indexing (0-based array, d = 2^power children per parent):
 *   parent of node i  = (i - 1) / d
 *   children of node i = d*i + 1  ...  d*i + d
 *
 * Performance: insert is O(log_d n), popMax is O(d * log_d n).
 */
public class PowerOfTwoMaxHeap {

    private final int childrenPerParent; // 2^power
    private final List<Integer> heap;

    public PowerOfTwoMaxHeap(int power) {
        if (power < 1) {
            throw new IllegalArgumentException("power must be at least 1");
        }
        this.childrenPerParent = 1 << power; // 2^power
        this.heap = new ArrayList<>();
    }

    /** Inserts a value, then bubbles it up until the heap property holds. */
    public void insert(int value) {
        heap.add(value);
        bubbleUp(heap.size() - 1);
    }

    /** Removes and returns the maximum element (the root). */
    public int popMax() {
        if (heap.isEmpty()) {
            throw new NoSuchElementException("Heap is empty");
        }
        int max = heap.get(0);
        int last = heap.remove(heap.size() - 1);
        if (!heap.isEmpty()) {
            heap.set(0, last);
            bubbleDown(0);
        }
        return max;
    }

    /** Returns the maximum element without removing it. */
    public int peekMax() {
        if (heap.isEmpty()) {
            throw new NoSuchElementException("Heap is empty");
        }
        return heap.get(0);
    }

    public int size() {
        return heap.size();
    }

    public boolean isEmpty() {
        return heap.isEmpty();
    }

    private void bubbleUp(int index) {
        while (index > 0) {
            int parentIndex = (index - 1) / childrenPerParent;
            if (heap.get(index) > heap.get(parentIndex)) {
                swap(index, parentIndex);
                index = parentIndex;
            } else {
                break;
            }
        }
    }

    private void bubbleDown(int index) {
        while (true) {
            int firstChildIndex = index * childrenPerParent + 1;
            if (firstChildIndex >= heap.size()) {
                break; // no children — this node is a leaf
            }
            // Find the largest child (at most childrenPerParent of them).
            int largestChildIndex = firstChildIndex;
            int lastChildIndex = Math.min(
                    firstChildIndex + childrenPerParent - 1, heap.size() - 1);
            for (int i = firstChildIndex + 1; i <= lastChildIndex; i++) {
                if (heap.get(i) > heap.get(largestChildIndex)) {
                    largestChildIndex = i;
                }
            }
            if (heap.get(largestChildIndex) > heap.get(index)) {
                swap(index, largestChildIndex);
                index = largestChildIndex;
            } else {
                break;
            }
        }
    }

    private void swap(int i, int j) {
        int temp = heap.get(i);
        heap.set(i, heap.get(j));
        heap.set(j, temp);
    }

    public static void main(String[] args) {
        // power = 2  =>  2^2 = 4 children per parent
        PowerOfTwoMaxHeap heap = new PowerOfTwoMaxHeap(2);
        int[] values = {10, 4, 15, 20, 8, 30, 5};
        for (int value : values) {
            heap.insert(value);
        }
        System.out.println("Max: " + heap.peekMax()); // 30
        System.out.print("Pop order: ");
        while (!heap.isEmpty()) {
            System.out.print(heap.popMax() + " ");
        }
        System.out.println();
    }
}
