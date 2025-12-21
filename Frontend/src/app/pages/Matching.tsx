import { useState } from "react";
import { Target, TrendingUp } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";
import { Textarea } from "../components/ui/textarea";
import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import { Progress } from "../components/ui/progress";
import { api } from "../../services/api";
import { motion, AnimatePresence } from "motion/react";

interface MatchResult {
  resume_id: string;
  candidate_name: string;
  match_score: number; // 0–100
  matched_skills: string[];
  missing_skills: string[];
  extra_skills: string[];
}

export function Matching() {
  const [jobDescription, setJobDescription] = useState("");
  const [isMatching, setIsMatching] = useState(false);
  const [matchResults, setMatchResults] = useState<MatchResult[]>([]);

  const performMatching = async () => {
    setIsMatching(true);
    setMatchResults([]);

    try {
      const res = await api.post("/api/jobs/match", {
        job: jobDescription,
        resume_ids: null,
      });
      setMatchResults(res.data);
    } catch (err) {
      console.error("Matching failed:", err);
    } finally {
      setIsMatching(false);
    }
  };

  const scoreColor = (score: number) => {
    if (score >= 80) return "text-emerald-400";
    if (score >= 60) return "text-amber-300";
    return "text-rose-400";
  };

  return (
    <div className="relative min-h-full">
      {/* glow */}
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top,_rgba(192,132,252,0.25),_transparent_55%)]" />

      <div className="relative mx-auto max-w-6xl space-y-8 px-2 py-6 md:px-6 md:py-8">
        {/* Header */}
        <header className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-xs font-semibold tracking-[0.2em] text-slate-400 uppercase">
              Talent–Role Matching
            </p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-50 md:text-4xl">
              ML‑powered candidate ranking
            </h1>
            <div className="mt-3 h-1.5 w-20 rounded-full bg-gradient-to-r from-sky-500 via-teal-400 to-emerald-400" />
          </div>
          <div className="flex items-center gap-2 rounded-full border border-slate-700 bg-slate-900/70 px-3 py-1 text-xs text-slate-400">
            <Target className="h-4 w-4 text-sky-300" />
            <span>Semantic similarity over parsed resumes</span>
          </div>
        </header>

        {/* Job Description */}
        <Card className="rounded-2xl border border-slate-700/80 bg-[#050716]/95 shadow-[0_0_32px_rgba(15,23,42,0.85)]">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base text-slate-100">
              <Target className="h-5 w-5 text-sky-300" />
              Job description
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Textarea
              placeholder="Paste the role description, key responsibilities and required skills..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="min-h-[200px] rounded-xl border-slate-700 bg-slate-950/90 font-mono text-sm text-slate-100"
            />
            <div className="flex flex-col gap-3 items-start justify-between text-sm text-slate-400 md:flex-row md:items-center">
              <p>{jobDescription.length} characters</p>
              <Button
                size="lg"
                onClick={performMatching}
                disabled={!jobDescription.trim() || isMatching}
                className="rounded-xl bg-gradient-to-r from-sky-500 via-indigo-500 to-violet-500 shadow-[0_0_30px_rgba(56,189,248,0.75)]"
              >
                {isMatching ? "Matching..." : "Match candidates"}
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Progress */}
        {isMatching && (
          <Card className="rounded-2xl border border-slate-700/80 bg-[#050716]/95">
            <CardContent className="space-y-3 p-6">
              <div className="flex items-center justify-between">
                <p className="font-medium text-slate-100">
                  Running semantic similarity analysis…
                </p>
                <Badge
                  variant="outline"
                  className="border-sky-400/50 bg-sky-500/10 text-[11px] uppercase tracking-wide text-sky-300"
                >
                  Processing
                </Badge>
              </div>
              <Progress value={70} className="h-2 rounded-full bg-slate-800" />
            </CardContent>
          </Card>
        )}

        {/* Results */}
        {matchResults.length > 0 && (
          <section className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-slate-50">
                Match results
              </h2>
              <Badge
                variant="outline"
                className="border-slate-600 bg-slate-900/70 text-xs text-slate-300"
              >
                {matchResults.length} candidates ranked
              </Badge>
            </div>

            <AnimatePresence>
              {matchResults.map((result, index) => (
                <motion.div
                  key={result.resume_id}
                  initial={{ opacity: 0, y: 18 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.07 }}
                >
                  <Card className="rounded-2xl border border-slate-700/80 bg-[#050716]/95">
                    <CardContent className="space-y-4 p-6">
                      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                        <div className="flex items-center gap-3">
                          <Badge
                            variant="outline"
                            className="rounded-full border-slate-600 bg-slate-900/70 text-[11px] text-slate-200"
                          >
                            #{index + 1}
                          </Badge>
                          <div>
                            <h3 className="text-lg font-semibold text-slate-50">
                              {result.candidate_name || "Unknown candidate"}
                            </h3>
                            <p className="text-xs uppercase tracking-[0.18em] text-slate-500">
                              Ranked by semantic similarity
                            </p>
                          </div>
                        </div>

                        <div className="text-right">
                          <div
                            className={`text-3xl font-bold ${scoreColor(
                              result.match_score
                            )}`}
                          >
                            {result.match_score}%
                          </div>
                          <p className="text-xs text-slate-400">Match score</p>
                        </div>
                      </div>

                      {/* Score bar */}
                      <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                        <motion.div
                          className="h-full bg-gradient-to-r from-sky-500 via-indigo-500 to-violet-500"
                          initial={{ width: 0 }}
                          animate={{ width: `${result.match_score}%` }}
                        />
                      </div>

                      {/* Explanation */}
                      <div className="grid gap-3 text-xs text-slate-200 md:grid-cols-3">
                        <div className="rounded-xl bg-slate-900/80 p-3">
                          <p className="mb-1 font-semibold text-emerald-300">
                            Matched skills
                          </p>
                          <p className="text-[11px] text-slate-300">
                            {result.matched_skills.length
                              ? result.matched_skills.join(", ")
                              : "None detected"}
                          </p>
                        </div>
                        <div className="rounded-xl bg-slate-900/80 p-3">
                          <p className="mb-1 font-semibold text-amber-300">
                            Missing skills
                          </p>
                          <p className="text-[11px] text-slate-300">
                            {result.missing_skills.length
                              ? result.missing_skills.join(", ")
                              : "No major gaps"}
                          </p>
                        </div>
                        <div className="rounded-xl bg-slate-900/80 p-3">
                          <p className="mb-1 font-semibold text-sky-300">
                            Extra skills
                          </p>
                          <p className="text-[11px] text-slate-300">
                            {result.extra_skills.length
                              ? result.extra_skills.join(", ")
                              : "No additional skills beyond JD"}
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </AnimatePresence>
          </section>
        )}

        {/* Empty state */}
        {!isMatching && matchResults.length === 0 && jobDescription && (
          <Card className="rounded-2xl border border-slate-700/70 bg-[#050716]/95">
            <CardContent className="p-12 text-center">
              <TrendingUp className="mx-auto mb-4 h-16 w-16 text-slate-500" />
              <h3 className="mb-2 text-xl font-semibold text-slate-50">
                Ready to match
              </h3>
              <p className="text-sm text-slate-400">
                Click <span className="font-medium">“Match candidates”</span> to
                run ML analysis and see ranked results.
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
