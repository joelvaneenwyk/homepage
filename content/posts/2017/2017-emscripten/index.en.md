---
weight: 2
title: "Emscripten"
date: 2017-05-20T15:58:26+08:00
lastmod: 2017-05-20T15:58:26+08:00
draft: false
description: "A 2017 development note on a Python architecture mismatch and integrating Emscripten with Visual Studio."
tags: ["News", "Programming", "JavaScript"]
categories: ["Development Notes"]
toc:
  auto: false
---

> **Archive note · May 2017**
> These notes cover the Windows toolchain for a VS Code plugin experiment in 2017. The exact Emscripten version and error text are missing from the original entry.

I have a vague memory of setting up Emscripten in the past and it not being that painful to setup, but this experience was less than pleasant.

The major issue I ran into was that `emcc.bat` called my default Python interpreter, which was 32-bit. The binaries in the Emscripten distribution were 64-bit.

The other problem is that vs-code always assumes that you install the plugin which results in copying files destructively into the MSBuild folder. This is, I suppose, fine for some people, but I want an out-of-the-box solution that just works. To do this, you need to have import statements in the vcxproj file for Visual Studio. This also means significant changes to vs-code.

There is a somewhat good example of this from the UE4 project.

Apparently there is an option to pass the config file path directly to emcc via `--em-config`. Otherwise it always tries to create one in your user folder which is not ideal.

## Other Notes

First off, let me just say that I am very impressed with the Emscripten project. It is fantastic that people are supporting this and opening up this whole new world to the web.

That being said, I do think the project needs a lot of work and code review. The Python files in emscripten project could really use a `pylint` pass and some standardization.

## Related

* [Loading native Node.js modules in extensions (VS Code #658)](https://github.com/microsoft/vscode/issues/658)
* [Missing npm dependencies in published extensions (vsce #54)](https://github.com/microsoft/vscode-vsce/issues/54)
* [DLL initialization failure with node-expat (VS Code #1589)](https://github.com/microsoft/vscode/issues/1589)
* [Using native Node.js modules in Electron](https://www.electronjs.org/docs/latest/tutorial/using-native-node-modules)
* [Native module support in VS Code (node-sourcekit #14)](https://github.com/RLovelett/node-sourcekit/issues/14)
* [DOSBox client and packaging script](https://github.com/cortezcristian/dosbox-client/tree/master/dosbox)
* [Running DOS programs in the browser with js-dos](https://github.com/caiiiycuk/js-dos)
* [VS Code extension guides and samples](https://code.visualstudio.com/api/extension-guides/overview)
* [VS Code HTML preview sample (April 2017)](https://github.com/microsoft/vscode-extension-samples/tree/6cff5691b1d384e7f6ac3a9e69905803f26f32ac/previewhtml-sample)

## Resources

* [Manually integrating Emscripten with Visual Studio 2010](https://github.com/emscripten-core/emscripten/blob/07b87426f898d6e9c677db291d9088c839197291/site/source/docs/building_from_source/manually_integrating_emscripten_with_vs2010.rst)
* [The vs-tool plugin for Visual Studio 2010](https://github.com/juj/vs-tool)
* [James Allison’s fork of vs-tool](https://github.com/james-allison/vs-tool)
