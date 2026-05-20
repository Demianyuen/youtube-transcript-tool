import { useState, useCallback } from "react";
import Head from "next/head";
import UrlInput from "../components/UrlInput";
import LanguageChips from "../components/LanguageChips";
import TranscriptView from "../components/TranscriptView";
import ActionBar from "../components/ActionBar";
import ErrorMessage from "../components/ErrorMessage";
import { extractVideoId } from "../lib/parseUrl";
import { fetchTranscript, fetchLanguages } from "../lib/api";

export default function Home() {
  const [transcript, setTranscript] = useState(null);
  const [languages, setLanguages] = useState([]);
  const [currentLang, setCurrentLang] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [videoId, setVideoId] = useState(null);

  const handleSubmit = useCallback(async (url) => {
    setError(null);
    setTranscript(null);
    setLanguages([]);

    const id = extractVideoId(url);
    if (!id) {
      setError({
        code: "INVALID_URL",
        message:
          "This doesn't look like a YouTube URL. Paste a link like youtube.com/watch?v=...",
      });
      return;
    }

    setVideoId(id);
    setLoading(true);

    try {
      const [data, langData] = await Promise.all([
        fetchTranscript(id, null),
        fetchLanguages(id),
      ]);
      setTranscript(data.data);
      setLanguages(langData.data);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleLanguageChange = useCallback(
    async (lang) => {
      setCurrentLang(lang);
      if (!videoId) return;
      setError(null);
      setLoading(true);
      try {
        const data = await fetchTranscript(videoId, lang);
        setTranscript(data.data);
      } catch (err) {
        setError(err);
      } finally {
        setLoading(false);
      }
    },
    [videoId]
  );

  return (
    <>
      <Head>
        <title>YT Transcript</title>
        <meta
          name="description"
          content="Instant YouTube video transcripts — paste a link and get the full transcript"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📝</text></svg>" />
      </Head>

      <main className="container">
        <h1 className="title">YT Transcript</h1>

        <UrlInput onSubmit={handleSubmit} loading={loading} />

        {error && <ErrorMessage error={error} />}

        {loading && <div className="loading">Fetching transcript...</div>}

        {languages.length > 0 && (
          <LanguageChips
            languages={languages}
            current={currentLang}
            onChange={handleLanguageChange}
          />
        )}

        {transcript && (
          <>
            <TranscriptView segments={transcript} />
            <ActionBar
              videoId={videoId}
              transcript={transcript}
              currentLang={currentLang}
            />
          </>
        )}

        {!transcript && !error && !loading && (
          <p className="empty-hint">
            Paste a YouTube URL above to get the full transcript instantly.
          </p>
        )}
      </main>
    </>
  );
}
