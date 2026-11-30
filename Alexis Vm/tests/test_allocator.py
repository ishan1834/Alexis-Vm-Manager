import unittest
from core.allocator import MemoryAllocator

class Tests(unittest.TestCase):
 def test_allocation_and_accounting(self):
  a=MemoryAllocator(1000);a.allocate('X',300);self.assertEqual(a.used,300);self.assertEqual(a.free_capacity,700);a.check()
 def test_first_fit(self):
  a=MemoryAllocator(1000);a.allocate('A',200);a.allocate('B',300);a.free('A');self.assertEqual(a.allocate('C',100),0)
 def test_best_fit(self):
  a=MemoryAllocator(1000,'Best Fit');a.allocate('A',300);a.allocate('B',100);a.allocate('C',100);a.allocate('D',100);a.free('A');a.free('C');self.assertEqual(a.allocate('E',90),400)
 def test_worst_fit(self):
  a=MemoryAllocator(1000,'Worst Fit');a.allocate('A',300);a.allocate('B',100);a.allocate('C',100);a.allocate('D',100);a.free('A');a.free('C');self.assertEqual(a.allocate('E',90),600)
 def test_deallocation(self):
  a=MemoryAllocator(1000);a.allocate('A',300);a.allocate('B',300);a.free('A');self.assertEqual(a.free_capacity,700)
 def test_compaction(self):
  a=MemoryAllocator(1000);a.allocate('A',200);a.allocate('B',200);a.allocate('C',200);a.free('B');m=a.compact();self.assertEqual(a.occupied()[1].start,200);self.assertEqual(a.largest_free,600);self.assertEqual(len(m),1)
 def test_fragmentation(self):
  a=MemoryAllocator(800);a.allocate('A',200);a.allocate('B',200);a.allocate('C',200);a.free('B');self.assertEqual(a.free_capacity,400);self.assertEqual(a.largest_free,200);self.assertAlmostEqual(a.fragmentation,.5)
 def test_invalid_duplicate(self):
  a=MemoryAllocator(1000);a.allocate('Alpha',100)
  with self.assertRaises(ValueError):a.allocate('alpha',10)
 def test_no_fit(self):
  a=MemoryAllocator(1000);a.allocate('A',600)
  with self.assertRaises(MemoryError):a.allocate('B',500)
if __name__=='__main__':unittest.main()
