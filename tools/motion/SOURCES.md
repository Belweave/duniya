# Where the motion data comes from

The clips of the grey room's figure are made of two open collections of motion capture. **No file of either is in Git.** `fetch.sh` downloads what is listed here into `data/`, which Git ignores, and keeps a file only if its SHA-256 is the one below. Both licences were read on 27 December 2026.

## 100STYLE

- **What it is.** Over four million frames of one actor walking and running in 100 styles, 60 frames a second. By Ian Mason, Sebastian Starke and Taku Komura. Page: <https://www.ianxmason.com/100style/>.
- **Licence.** Creative Commons Attribution 4.0 International ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)): you may copy it, change it and use it in something you sell, if you give credit.
- **Credit to give** wherever the data, or anything made from it, is shown or shipped: "The 100STYLE Dataset - Ian Mason". The paper is Mason, Starke, Komura, *Real-Time Style Modelling of Human Locomotion via Feature-Wise Transformations and Local Motion Phases*, Proc. ACM Comput. Graph. Interact. Tech. 5(1), 2022, doi:10.1145/3522618.
- **Copy used.** Zenodo record 8127870, <https://zenodo.org/records/8127870>, the file `100STYLE.zip` (1.4 GB). `zip_range.py` reads the zip's directory and then only the bytes of the files wanted.

| File in `data/100style/` | Path in the archive | Bytes | SHA-256 |
|---|---|---|---|
| `Neutral_BW.bvh` | `100STYLE/Neutral/Neutral_BW.bvh` | 6072424 | `cfa225ff3a29a38d11ecd1b72fa0d917ca6c3dc3b24b3d09a4cb5c28ee9dc5b9` |
| `Neutral_FR.bvh` | `100STYLE/Neutral/Neutral_FR.bvh` | 3262894 | `f46ca526027a3654c8939a0123413f6008906fb32125d5e885eafcaa830831cb` |
| `Neutral_FW.bvh` | `100STYLE/Neutral/Neutral_FW.bvh` | 5504825 | `2f28800baa299547c42c257d1c926172542a1e69b46a3d3e6aa0aded0e9b40f6` |
| `Neutral_ID.bvh` | `100STYLE/Neutral/Neutral_ID.bvh` | 1465227 | `71aead2e3246bdb47a5b839cb3e60e0574e9a1a046c071cc147e2922a35f259f` |
| `Neutral_SR.bvh` | `100STYLE/Neutral/Neutral_SR.bvh` | 2504110 | `804046d4d29109515fa3f6268f85873bab1dc3d08b87dabbe644eddbf00aec71` |
| `Neutral_SW.bvh` | `100STYLE/Neutral/Neutral_SW.bvh` | 4373576 | `07225ded6df11c4eb97a7b42e6121a9e985ae7e8d0f56f9ca971429f9c507ad9` |
| `Neutral_TR1.bvh` | `100STYLE/Neutral/Neutral_TR1.bvh` | 5015288 | `11e5f654daae97e3cc80432a7a89965749337b32571cad6ad71a1d1e6e8ff746` |

## CMU Graphics Lab Motion Capture Database

- **What it is.** 2,548 takes of many actors, 120 frames a second. Page: <http://mocap.cs.cmu.edu/>.
- **Licence**, in the page's own words: "This dataset of motions is free for all uses." "You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form." So a clip made from it may ship inside a game you sell. A paid pack of such clips may not be sold.
- **Credit the page asks for**: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- **Copy used.** CMU's own skeleton (`.asf`) and motion (`.amc`) files as the Internet Archive keeps them, because CMU's server did not answer on that day. No third party's conversion is used, so CMU's terms are the only ones. The address of each is `https://web.archive.org/web/<capture>id_/http://mocap.cs.cmu.edu/subjects/<actor>/<file>`.

| File in `data/cmu/` | Capture | Bytes | SHA-256 |
|---|---|---|---|
| `09.asf` | `20170710001917` | 7260 | `be10dbce393fd60a2d322410032d618757afcc5bb2f7a508d887c5b0213f1897` |
| `09_01.amc` | `20161104155827` | 118653 | `02c94e8c2d4d2ff05f9a784f06403700c2c9d7caedd9bd92b50284d1a05f2bee` |
| `09_12.amc` | `20151006232351` | 1532758 | `659c4a288a23c1911be11b5d167aed05ed7ee69a732031d491bb3ccac3119b97` |
| `104.asf` | `20160825233728` | 7269 | `89cbe32f72f93c1fd71df364d2dd7a15a6738b19f20bf3858d211bf9460c0c0b` |
| `104_56.amc` | `20160825223017` | 293335 | `aef6e60d4e357fdb08186ed43dd94a0147462d7b6a9f869e10029b6e3e690f93` |
| `127.asf` | `20160825200200` | 7256 | `5c28c8c780fd5ae9ece226fbfce83dbce140a11394f183cca3376d238a33f395` |
| `127_03.amc` | `20160825195110` | 267471 | `110c379c8f383733ae982484e556ceaeb667f8e687d4258c0fce20405ed5ca0f` |
| `127_04.amc` | `20160825194246` | 358609 | `3975f596aaea89fbfddd6e1900ad5748ed5230b598cac1d1f33e27061470ec31` |
| `141.asf` | `20160825184433` | 7269 | `e32993b8079c0914ed4d865ad53f7b9646398808855233e6f650d4f4417df2bb` |
| `141_25.amc` | `20160825183423` | 490097 | `1e067a4a99a8a49af66a719451b20e9b51555bc0ec8821a6eb3995fa764f7803` |
| `143.asf` | `20160825172315` | 7264 | `6d7207da3bb9eceeaa32f23fb641b69f5836d11242b00c052e7d64f0cbe20a35` |
| `143_42.amc` | `20160818160957` | 428495 | `ac76bc5b1b11f9b3e3df85131d64320ffba533996d605b1d736f53cdb66cc9b8` |
| `16.asf` | `20170710055954` | 7257 | `2323f876564610f84bfbec9b90b8ebffb57515673b7f4a45b0fb0849af465bdb` |
| `16_55.amc` | `20170710101354` | 144219 | `3a07233c0ce26e213588b409252a9fcbdb81dc0d87bc3e2920cef3bde00b7589` |
| `16_56.amc` | `20050124035736` | 134838 | `3aeb3c8d77d7f1a56908d8acdef09178abf0131db85e4173b9e503d88fd1d716` |
| `16_57.amc` | `20170710101903` | 214195 | `ae00399e82615e63be9590e0e11c679a5f033111a656e9ffbbb0a3e3060a01cd` |

What the takes are, and which of their frames are used, is in [`pkg/walk/runs.txt`](../../pkg/walk/runs.txt). In a few takes a foot is turned past the limits that the actor's own file gives. The tool counts those frames and prints the number.
