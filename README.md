# yontu-derlem

Human and model-written texts in Turkish and English, collected to calibrate the rules of [yontu](https://github.com/senrecep/yontu) (a Turkish humanizer and TDK linter) and yontu English. Every human text was written before 2022-11-30, the release of ChatGPT. Every model text answers a fixed prompt, and the same prompts were sent to several model families.

The dataset lets anyone repeat the measurements in yontu's [calibration notes](https://github.com/senrecep/yontu/blob/main/docs/calibration.md): how often a rule fires per 1,000 words in human text, and how well it separates human text from model text.

Türkçe özet aşağıda.

## Contents

| Folder | What | Texts |
|---|---|---|
| `tr/insan/` | Turkish human texts, round 1: `teknik` (technical docs) and `commit` (commit messages) | see `stats.json` |
| `tr/insan2/` | Turkish human texts, round 2: `akademik`, `haber` (news), `blog`, `hukuk` (law), `ui` (interface strings) | |
| `tr/insan-nc/` | Turkish human texts under non-commercial licenses (CC BY-NC-SA, CC BY-NC-ND), kept apart | |
| `tr/karsi/` | Turkish model answers: 50 prompts per register, 7 registers, 7 model families | |
| `tr/karsi-blog-kisisel/` | An earlier set of Turkish blog answers, to prompts for personal lifestyle posts (`prompts.txt`). Replaced on 2026-12-07 because the human `blog` texts are developer blogs; kept for reuse, not used in the measurement | |
| `tr/prompts/` | The Turkish prompts, one per line: `<id>\t<prompt>` | |
| `tr/tdk-etiket/` | Model labels for a sample of TDK spelling findings on the human texts (real mistake or false alarm). Written by language models, not checked by a person | |
| `en/insan/` | English human texts: `docs`, `commit`, `blog`, by native writers and by writers whose first language is not English | |
| `en/karsi/` | English model answers: 50 prompts per register, 3 registers, 7 model families | |
| `en/karsi-blog-kisisel/` | An earlier set of English blog answers, to prompts for personal lifestyle posts (`prompts.txt`). It was replaced because the human `blog` texts are technical and public-sector posts; kept for reuse, not used in the measurement | |
| `en/prompts/` | The English prompts | |
| `en/kural/` | The rule mining records for both languages: the scoring scripts (`puan.py` scores the development parts only), every candidate with its reviewer's verdict (`aday-sonuc*.json` for English, `tr-aday-sonuc.json` for Turkish), the held-out gates fixed before scoring (`kapi-*.txt`) and the held-out scores (`*hepsi-ayri*.json`). The scripts carry the maintainer's local paths | |
| `en/kaynaklar.tsv` | The English source list: repository, commit, path and line range of every English human text, with its sha256 | |
| `LICENSES/` | The full text of every license used, named by SPDX id | |
| `dislanan.tsv` | Texts left out of this release, with their sources (see Licenses) | |

`stats.json` gives the number of texts and words of each folder.

## Manifests

Each folder has a `manifest.tsv`, tab separated, one row per text. `sha256` is the hash of the file bytes.

Human texts: `path`, `register`, `lang`, `source` (where the text came from, enough to find it again), `license` (as found at the source), `spdx` (the SPDX id of that license, empty for Turkish legislation and court decisions, which are free under FSEK article 31), `date` (when it was written; for a commit message, the author date), `sha256`, `native` (English only: `yes` or `no`, decided from project-level evidence such as the organization's country, never from a person's name).

Model answers: `path`, `register`, `lang`, `model` (the model id the provider reported), `date` (the day the answer was generated), `prompt` (the prompt id), `sha256`.

## How it was made

- Human texts come from public sources with a license, read at a fixed commit or date before 2022-11-30. The selection rules were fixed before any text was linted, and no text was picked or dropped because of how it reads. The texts are verbatim, typos included, so spelling rules can be measured. For English, the rules and the four audit rounds are recorded in `en/kaynaklar.tsv` and in yontu's `docs/calibration.md`. `scripts/derlem_en.py` in the yontu repository downloads the English texts again from `en/kaynaklar.tsv` and checks every hash.
- Model answers were generated from 2026-12-05 to 2026-12-07. Claude answers came from Claude Code (`claude -p`, one turn, no tools); the other families through OpenRouter, each prompt sent once with default settings. The answer is stored as returned, with line endings made LF.
- The English Claude answer to `docs-10` is missing: the model tried to look for a CSV file instead of answering, three times.
- The English blog prompts were rewritten on 2026-12-06 to match the genre of the human blog texts (first-person posts on team engineering, government digital team and personal developer blogs); all 7 families answered the new prompts. The Turkish blog prompts were rewritten the same way on 2026-12-07, to match the Turkish developer blogs, and their fenced code blocks were cut, because the human posts had their code removed.

## Licenses

- Model answers, the prompts, the manifests and this README: [CC BY 4.0](LICENSE).
- Each human text keeps the license of its source, given in the `license` and `spdx` columns of its manifest. The license texts are in `LICENSES/`. When you reuse a human text, follow its own license: attribution for the CC BY and MIT families, share-alike for CC BY-SA and the GPL family.
- `tr/insan-nc/` holds texts under CC BY-NC-SA or CC BY-NC-ND: non-commercial use only, and the NC-ND texts may not be modified.
- `dislanan.tsv` lists 8 English blog posts whose repositories license only the site theme, not the posts. They are not included; the source list still points to them.
- Model answers: the providers' terms say the user owns the output. Some providers forbid using their output to train models that compete with them; check the terms of the provider named in `model` before training on its answers.
- Commit messages are reproduced as written, including any `Signed-off-by` or `Co-authored-by` lines with names and e-mail addresses that were public in the source repository.

## Citation

```
yontu-derlem: Turkish and English human and model texts for calibrating yontu, 2026.
https://github.com/senrecep/yontu-derlem
```

## Türkçe

yontu kurallarını ölçmek için toplanan insan ve model metinleri. İnsan metinlerinin hepsi 2022-11-30'dan önce yazıldı. Model metinleri, aynı istemlere yedi model ailesinin verdiği cevaplar. Türkçe blog istemleri 2026-12-07'de yazılım geliştirici bloglarına göre yeniden yazıldı; eski cevaplar `tr/karsi-blog-kisisel/` klasöründe duruyor. Bir kuralın insan metninde 1.000 kelimede kaç kez tetiklendiği ve insan metnini model metninden ne kadar ayırdığı bu veriyle yeniden ölçülebilir.

Model cevapları, istemler ve manifestler CC BY 4.0 lisansıyla yayınlanıyor. Her insan metni kaynağının lisansını korur; lisans `manifest.tsv` dosyasındaki `license` ve `spdx` sütunlarında, lisans metinleri `LICENSES/` klasöründedir. Ticari olmayan kullanıma izin veren metinler `tr/insan-nc/` klasöründe ayrı duruyor. Yalnız site temasına lisans veren 8 İngilizce blog yazısı alınmadı; kaynakları `dislanan.tsv` dosyasındadır.
