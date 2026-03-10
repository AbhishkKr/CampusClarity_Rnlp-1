import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  Divider,
} from '@mui/material';
import {
  Tag as TagIcon,
  LocalOffer as TopicIcon,
  Psychology as BrainIcon,
  SentimentSatisfied as HappyIcon,
  SentimentDissatisfied as SadIcon,
  SentimentNeutral as NeutralIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';

const sentimentIcons = {
  positive: HappyIcon,
  negative: SadIcon,
  neutral: NeutralIcon,
};

const sentimentColors = {
  positive: '#059669',
  negative: '#dc2626',
  neutral: '#6b7280',
};

const Sidebar = ({ entities, sentiment }) => {
  const hasContent = entities || sentiment;

  return (
    <Paper
      elevation={0}
      sx={{
        width: 300,
        borderLeft: 1,
        borderColor: 'divider',
        bgcolor: 'grey.50',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <Box sx={{ p: 2 }}>
        <Typography
          variant="h6"
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 1,
            color: 'primary.main',
            mb: 2,
          }}
        >
          <BrainIcon /> AI Insights
        </Typography>

        <AnimatePresence>
          {hasContent ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {entities && (entities.nouns.length > 0 || entities.verbs.length > 0) && (
                <Box sx={{ mb: 3 }}>
                  <Typography
                    variant="subtitle2"
                    color="text.secondary"
                    sx={{ mb: 1 }}
                  >
                    Detected Entities
                  </Typography>

                  {entities.nouns.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                      <Typography
                        variant="caption"
                        sx={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: 0.5,
                          mb: 1,
                          color: 'text.secondary',
                        }}
                      >
                        <TopicIcon fontSize="small" /> Topics
                      </Typography>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {entities.nouns.map((noun, index) => (
                          <Chip
                            key={index}
                            label={noun}
                            size="small"
                            color="primary"
                            variant="outlined"
                          />
                        ))}
                      </Box>
                    </Box>
                  )}

                  {entities.verbs.length > 0 && (
                    <Box>
                      <Typography
                        variant="caption"
                        sx={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: 0.5,
                          mb: 1,
                          color: 'text.secondary',
                        }}
                      >
                        <TagIcon fontSize="small" /> Actions
                      </Typography>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {entities.verbs.map((verb, index) => (
                          <Chip
                            key={index}
                            label={verb}
                            size="small"
                            color="primary"
                            variant="outlined"
                          />
                        ))}
                      </Box>
                    </Box>
                  )}
                </Box>
              )}

              {sentiment && (
                <Box>
                  <Typography
                    variant="subtitle2"
                    color="text.secondary"
                    sx={{ mb: 1 }}
                  >
                    Message Sentiment
                  </Typography>
                  <Paper
                    elevation={0}
                    sx={{
                      p: 1.5,
                      bgcolor: `${sentimentColors[sentiment]}15`,
                      borderRadius: 2,
                      display: 'flex',
                      alignItems: 'center',
                      gap: 1,
                    }}
                  >
                    {React.createElement(sentimentIcons[sentiment], {
                      sx: { color: sentimentColors[sentiment] },
                    })}
                    <Typography
                      sx={{
                        color: sentimentColors[sentiment],
                        fontWeight: 500,
                      }}
                    >
                      {sentiment.charAt(0).toUpperCase() + sentiment.slice(1)}
                    </Typography>
                  </Paper>
                </Box>
              )}
            </motion.div>
          ) : (
            <Typography color="text.secondary" variant="body2">
              No insights available yet. Start a conversation to see AI analysis.
            </Typography>
          )}
        </AnimatePresence>
      </Box>
    </Paper>
  );
};

export default Sidebar;
