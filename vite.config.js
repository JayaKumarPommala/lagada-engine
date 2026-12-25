import {defineConfig} from 'vite';
import {resolve} from 'node:path';
export default defineConfig({
  base:'./',
  publicDir:false,
  build:{
    outDir:'public/docs/ui',
    emptyOutDir:true,
    sourcemap:false,
    rollupOptions:{
      input:{atlas:resolve(import.meta.dirname,'frontend/atlas.jsx'),corpus:resolve(import.meta.dirname,'frontend/corpus.jsx')},
      output:{entryFileNames:'[name].js',chunkFileNames:'chunks/[name]-[hash].js',assetFileNames:'[name]-[hash][extname]'}
    }
  }
});
