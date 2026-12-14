"""Checks for 2D non-3D stylization and untouched human movement."""
import unittest

import cv2
import numpy as np

from paint_motion import paint_cel

class PaintedMotionTests(unittest.TestCase):
    def test_color_flatten_and_ink_contours(self):
        rng=np.random.default_rng(934)
        image=rng.integers(0,255,size=(120,220,3),dtype=np.uint8)
        out=paint_cel(image)
        self.assertEqual(out.shape,image.shape)
        self.assertEqual(out.dtype,np.uint8)
        self.assertGreater(float(np.abs(out.astype(int)-image.astype(int)).mean()),4)

    def test_same_frame_is_deterministic_no_random_flicker(self):
        yy,xx=np.indices((110,180))
        frame=np.dstack(((xx*3)%255,(yy*3)%255,((xx+yy)*2)%255)).astype(np.uint8)
        a=paint_cel(frame)
        b=paint_cel(frame.copy())
        np.testing.assert_array_equal(a,b)

    def test_moving_subject_keeps_shape_and_position(self):
        # Source subject square moves; its apparent shape/location survives.
        f1=np.full((130,240,3),205,dtype=np.uint8)
        f2=f1.copy()
        cv2.rectangle(f1,(25,35),(90,113),(32,45,170),-1)
        cv2.rectangle(f2,(125,35),(190,113),(32,45,170),-1)
        a=paint_cel(f1)
        b=paint_cel(f2)
        # Different painted frames and color remains dark on actual positions.
        self.assertGreater(float(np.abs(a.astype(int)-b.astype(int)).mean()),5)
        self.assertLess(int(a[65,45].mean()),int(a[65,150].mean()))
        self.assertLess(int(b[65,150].mean()),int(b[65,45].mean()))

if __name__=="__main__":
    unittest.main()
