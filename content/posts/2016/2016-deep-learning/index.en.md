---
title: "Deep Learning"
date: 2016-01-27T15:58:26+08:00
lastmod: 2016-01-27T15:58:26+08:00
description: "A 2016 note on why Python could not import Caffe on Windows and which directory belonged on PYTHONPATH."
tags: ["News", "Programming", "JavaScript"]
categories: ["News"]
weight: 2
draft: false
toc:
  auto: false
---

> **Archive note · January 2016**
> This example uses the Windows build of Caffe and 64-bit Anaconda from that period.

Turns out deep learning is kind of a big deal right now and for good reason. It's cool, powerful, GPU-friendly, and just pretty great. I wanted to be a part of the fun and realized it wasn't as easy to do for Windows developers. But the good news is that it is actually supported.

Found this useful: <https://www.quora.com/How-does-Enthought-Canopy-compare-to-Anaconda>

## Importing Caffe

I ran into [this import problem](https://github.com/BVLC/caffe/issues/782) while working on it. The trick was to point `PYTHONPATH` at the directory containing the `caffe` package. On my machine that was `D:\Tools\caffe\Build\x64\Release\pycaffe`. The `caffe` subdirectory sits one level too deep for `import caffe`.

## Resources

* <https://www.scipy.org/install.html>
* <https://www.enthought.com/products/canopy/>
* <https://github.com/google/deepdream/blob/master/dream.ipynb>
* <https://docs.google.com/presentation/d/1UeKXVgRvvxg9OUdh_UiC5G71UMscNPlvArsWER41PsU/edit#slide=id.gc2fcdcce7_216_0>
