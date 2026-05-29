# Transformer Attention Implementation Notes

## Overview

- Scaled dot-product attention compares query vectors with key vectors and uses the result to mix value vectors.
- The scale factor is important because large dot products can make softmax too sharp early in training.
- Multi-head attention lets the model represent different relation types in parallel subspaces.
- Causal masks prevent a decoder from reading future tokens during language modeling.
- Padding masks prevent attention from flowing into artificial padding positions.
- Rotary position embeddings encode relative position by rotating query and key dimensions.
- Grouped-query attention reduces key-value cache size by sharing key and value heads across multiple query heads.
- Flash attention improves memory behavior by tiling the softmax computation instead of materializing the full attention matrix.

## Note 1

- The key-value cache is central to fast autoregressive inference.
- Long-context inference is often limited by memory bandwidth rather than arithmetic throughput.
- Attention scores are not reliable explanations by themselves, but they are useful debugging signals.
- Layer normalization placement changes optimization behavior; pre-norm architectures are usually easier to train at depth.
- Residual streams carry information across layers and make it possible for later blocks to refine earlier features.
- Numerical precision matters because softmax and normalization can amplify small errors.
- A robust implementation tests shapes, masks, dtype behavior, and equivalence between cached and uncached decoding.
- When debugging attention, inspect whether masked positions receive zero probability after softmax.

## Note 2

- For small models, simple attention is easier to audit than heavily optimized kernels.
- For large models, optimized kernels are required to reach acceptable throughput.
- A clean implementation separates projection, masking, attention calculation, output projection, and cache updates.
- Most attention bugs are shape bugs, mask polarity bugs, or cache-position bugs.
- Scaled dot-product attention compares query vectors with key vectors and uses the result to mix value vectors.
- The scale factor is important because large dot products can make softmax too sharp early in training.
- Multi-head attention lets the model represent different relation types in parallel subspaces.
- Causal masks prevent a decoder from reading future tokens during language modeling.

## Note 3

- Padding masks prevent attention from flowing into artificial padding positions.
- Rotary position embeddings encode relative position by rotating query and key dimensions.
- Grouped-query attention reduces key-value cache size by sharing key and value heads across multiple query heads.
- Flash attention improves memory behavior by tiling the softmax computation instead of materializing the full attention matrix.
- The key-value cache is central to fast autoregressive inference.
- Long-context inference is often limited by memory bandwidth rather than arithmetic throughput.
- Attention scores are not reliable explanations by themselves, but they are useful debugging signals.
- Layer normalization placement changes optimization behavior; pre-norm architectures are usually easier to train at depth.

## Note 4

- Residual streams carry information across layers and make it possible for later blocks to refine earlier features.
- Numerical precision matters because softmax and normalization can amplify small errors.
- A robust implementation tests shapes, masks, dtype behavior, and equivalence between cached and uncached decoding.
- When debugging attention, inspect whether masked positions receive zero probability after softmax.
- For small models, simple attention is easier to audit than heavily optimized kernels.
- For large models, optimized kernels are required to reach acceptable throughput.
- A clean implementation separates projection, masking, attention calculation, output projection, and cache updates.
- Most attention bugs are shape bugs, mask polarity bugs, or cache-position bugs.

## Note 5

- Scaled dot-product attention compares query vectors with key vectors and uses the result to mix value vectors.
- The scale factor is important because large dot products can make softmax too sharp early in training.
- Multi-head attention lets the model represent different relation types in parallel subspaces.
- Causal masks prevent a decoder from reading future tokens during language modeling.
- Padding masks prevent attention from flowing into artificial padding positions.
- Rotary position embeddings encode relative position by rotating query and key dimensions.
- Grouped-query attention reduces key-value cache size by sharing key and value heads across multiple query heads.
- Flash attention improves memory behavior by tiling the softmax computation instead of materializing the full attention matrix.

## Note 6

- The key-value cache is central to fast autoregressive inference.
- Long-context inference is often limited by memory bandwidth rather than arithmetic throughput.
- Attention scores are not reliable explanations by themselves, but they are useful debugging signals.
- Layer normalization placement changes optimization behavior; pre-norm architectures are usually easier to train at depth.
- Residual streams carry information across layers and make it possible for later blocks to refine earlier features.
- Numerical precision matters because softmax and normalization can amplify small errors.
- A robust implementation tests shapes, masks, dtype behavior, and equivalence between cached and uncached decoding.
